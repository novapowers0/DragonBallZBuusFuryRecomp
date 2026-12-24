"""Learn short combat sequences from private GBAS v6 checkpoints in Satan City."""
import argparse
import json
import struct
from pathlib import Path
from gamebot_route import load_bot, position, replay, require, ROOT
from check_release import png


def health(folder):
    image = png(folder/'last.png', 240)
    count = 0
    for x in range(38, 84):
        offset = 3*(12*240+x)
        r,g,b = image[offset:offset+3]
        count += r > max(g,b)+35
    return count


def level_window(folder):
    # The small message after gaining a level has a fixed gold rim and green fill.
    pixels = png(folder/'last.png',240)
    band = ((255,214,0),(0,74,0),(0,115,0))
    def matches(y, rgb, columns):
        return all(pixels[3*(y*240+x):3*(y*240+x)+3] == bytes(rgb) for x in columns)

    if all(matches(y,rgb,(52,90,150,185)) for y,rgb in enumerate(band,91)):
        return True
    # The first small box expands from the centre before the text appears.
    # Require both borders and a blank interior to avoid matching scenery.
    return all(matches(y,rgb,(108,115,120,125,132)) for y,rgb in
               ((113,band[1]),(114,(0,0,0)),(126,(0,0,0)),(127,band[0])))



def enemies(folder):
    data = (folder/'last.state').read_bytes()
    require(data[:8] == b'GBAS\x06\0\0\0','Expected version 6')
    offset = 52
    for _ in range(struct.unpack_from('<I',data,48)[0]):
        name,size = struct.unpack_from('<4sI',data,offset)
        offset += 8
        if name == b'BUS0':
            break
        offset += size
    else:
        raise ValueError('Missing memory')
    require(size >= 0x48000 and offset+size <= len(data),'Incomplete bus')
    bus = memoryview(data)[offset:offset+0x48000]
    result = []
    for i in range(0,0x40000-0x1a8,4):
        if struct.unpack_from('<I',bus,i)[0] == 0x0804c484:
            # Only ignore the stationary figure at Videl's spot in the verified
            # school scene. The same stat triple occurs on circus enemies.
            if (struct.unpack_from('<I',bus,0x41b94)[0] == 0x202bf44
                    and struct.unpack_from('<ii',bus,i+0x1a0) == (120*256,160*256)
                    and struct.unpack_from('<HHH',bus,i+0x1b2) == (14,18,18)):
                continue
            x,y = struct.unpack_from('<ii',bus,i+0x1a0)
            result.append((x/256,y/256))
    return result


def distance(p,e):
    return abs(p.x-e[0])+abs(p.y-e[1])


def sequence(bot,p,foe,action):
    x,y = foe
    direction = bot.acercar(p,foe,1)
    if direction == '-':
        direction = 'UP'
    if action == 'line':
        direction = ('UP' if y<p.y else 'DOWN') if abs(y-p.y)>7 else ('LEFT' if x<p.x else 'RIGHT')
    if action == 'beam':
        return f'0 {direction}\n4 B\n124 -\n'
    if action == 'guard':
        return f'0 R\n23 -\n26 {direction}+A\n32 {direction}\n38 {direction}+A\n48 -\n'
    if action == 'stand':
        return f'0 {direction}\n3 A\n9 -\n15 A\n21 -\n27 A\n33 -\n39 A\n48 -\n'
    if action == 'ki':
        return f'0 {direction}\n4 {direction}+B\n48 -\n'
    if action == 'rush':
        return f'0 {direction}\n4 -\n8 {direction}\n24 {direction}+A\n32 {direction}\n40 {direction}+A\n48 -\n'
    return ''.join(f"{i} {direction}"+('+A' if i%12==0 else '')+'\n' for i in range(0,48,6))+'48 -\n'


def run(args):
    bot = load_bot(args.bot)
    root = args.output.resolve()
    require(not root.is_relative_to(ROOT) and 1 <= args.steps <= 100,'Invalid output or budget')
    root.mkdir(parents=True,exist_ok=False)
    current = args.start
    history = []
    rewards = dict.fromkeys(('punch','line','ki','rush'),0)
    basic = set(rewards)
    if args.defend:
        rewards.update(guard=0,stand=0)
    if args.beam:
        rewards['beam'] = 0
    if args.learn:
        saved = json.loads(args.learn.read_text())['rewards']
        require(basic <= saved.keys() <= rewards.keys(),'Unknown moves')
        rewards.update(saved)
    for step in range(args.steps):
        p = position(bot,current)
        foes = enemies(current)
        hp = health(current)
        if not p or not foes or hp <= 2:
            break
        foe = min(foes,key=lambda e:distance(p,e))
        trials = []
        seen = set()
        actions = ['advance'] if level_window(current) else sorted(rewards,key=rewards.get,reverse=True)
        for action in actions:
            keys = ('0 A\n5 -\n26 A\n31 -\n' if action == 'advance'
                    else sequence(bot,p,foe,action))
            if keys in seen:
                continue
            seen.add(keys)
            dest = root/f'{step}-{action}'
            script = dest.with_suffix('.txt')
            script.write_text(keys,encoding='ascii')
            replay(argparse.Namespace(**{k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')},
                output=dest,inputs=script,frames=128 if action=='beam' else 52,
                reference=None,shortcuts=False,
                save=None,resume=current,expect_save=False))
            next_p = position(bot,dest)
            remaining = enemies(dest)
            life = health(dest)
            gap = min((distance(next_p,e) for e in remaining), default=0) if next_p else 999
            score = 80*(len(foes)-len(remaining))+4*(life-hp)-max(0,gap-16)/8
            if life <= 2 or not next_p:
                score = -1000
            trials.append(dict(move=action,hp=life,actors=len(remaining),gap=gap,score=score))
            if action != 'advance':
                rewards[action] = round(.75*rewards[action]+.25*max(-80,score),3)
            if score >= 0:
                break
        best = max(trials,key=lambda t:t['score'])
        if best['score'] > -1000:
            current = root/f"{step}-{best['move']}"
        history.append(dict(start_hp=hp,trials=trials,selected=current.name))
        print(step,current.name,best,flush=True)
        (root/'learning.json').write_text(json.dumps(dict(rewards=rewards,history=history,
            checkpoint=str(current)),indent=2))
        if best['score'] <= -1000:
            break


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--overlay',type=Path)
    cli.add_argument('--learn',type=Path)
    cli.add_argument('--steps',type=int,default=10)
    cli.add_argument('--defend',action='store_true',help='Include blocks and stationary combos')
    cli.add_argument('--beam',action='store_true',help='Try a held B attack with a beam selected')
    run(cli.parse_args())
