"""GameBot's local navigation policy, with bounded GBAS v6 feedback and retries."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys
from replay_route import run as replay, digest
from check_release import require, ROOT


def load_bot(src):
    spec = importlib.util.spec_from_file_location('buu_167', src)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def position(bot, folder):
    data = (folder/'last.state').read_bytes()
    require(digest(folder/'last.state') == json.loads((folder/'report.json').read_text())['state'],
            'Changed state')
    mark, version, rom, count = struct.unpack_from('<4sI40sI', data)
    if version != 6:
        return bot.posicion(data)
    require(mark == b'GBAS' and rom == bot.ROM_ES and 1 <= count <= 32, 'Wrong state')
    offset = 52
    blocks = {}
    for _ in range(count):
        tag, size = struct.unpack_from('<4sI', data, offset)
        offset += 8
        require(offset+size <= len(data) and tag not in blocks, 'Bad section')
        blocks[tag] = memoryview(data)[offset:offset+size]
        offset += size
    bus = blocks[b'BUS0']
    require(offset == len(data) and len(bus) >= 0x48000, 'Invalid memory map')
    actor = struct.unpack_from('<I', bus, 0x41b94)[0]
    ptr = actor-0x02000000
    # During the north exit the player slot briefly points at the transition object.
    if actor == 0 or (0 <= ptr <= 0x3fffc and ptr%4 == 0 and
                      struct.unpack_from('<I',bus,ptr)[0] == 0x0804e454):
        return None
    require(0 <= ptr <= 0x40000-0x1a8 and ptr%4 == 0 and
            struct.unpack_from('<I',bus,ptr)[0] == 0x0804c9f0, 'Unknown actor')
    x,y = struct.unpack_from('<ii',bus,ptr+0x1a0)
    cx,cy = struct.unpack_from('<ii',bus,0x419cc)
    return bot.Posicion(actor,x/256,y/256,cx,cy)


def run(args):
    bot = load_bot(args.bot)
    root = args.output.resolve()
    require(not root.is_relative_to(ROOT) and 1 <= args.steps <= 100, 'Invalid output or budget')
    root.mkdir(parents=True, exist_ok=False)
    current = args.start
    pos = position(bot,current)
    require(pos is not None, "Wait for the scene to finish loading")
    goal = args.target
    memory = {'speed':{}, 'blocked':{}, 'trials':[]}
    if args.learn:
        prior = json.loads(args.learn.read_text())
        memory.update(speed=prior['speed'], blocked=prior['blocked'])
    visits = {}
    for i in range(args.steps):
        preferred = bot.acercar(pos,goal,4)
        if preferred == '-':
            print('Reached',goal)
            break
        key = f'{pos.actor}:{round(pos.x/8)}:{round(pos.y/8)}'
        blocked = memory['blocked'].setdefault(key,[])
        sideways = ['RIGHT','LEFT'] if preferred in ('UP','DOWN') else ['UP','DOWN']
        if (goal[0] < pos.x if preferred in ('UP','DOWN') else goal[1] > pos.y):
            sideways.reverse()
        candidates = [s for s in [preferred]+sideways if s not in blocked]
        direction = min(candidates, key=lambda s: visits.get((key,s),0), default=None)
        visits[key,direction] = visits.get((key,direction),0)+1
        if not direction or visits[key,direction] > 2:
            print('Blocked',key)
            break
        rate = memory['speed'].get(direction,1.5)
        dist = abs(goal[0]-pos.x) if direction in ('LEFT','RIGHT') else abs(goal[1]-pos.y)
        frames = max(4,min(40,round(dist/rate))) if direction == preferred else 16
        script = root/f'{i}.txt'
        if args.attack:
            lines = [f'{t} {direction}'+('+A' if t%12 == 0 else '') for t in range(0,frames,6)]
        else:
            lines = [f'0 {direction}']
        script.write_text('\n'.join(lines+[f'{frames} -'])+'\n',encoding='ascii')
        target = root/f'step-{i}'
        replay(argparse.Namespace(exe=args.exe,config=args.config,rom=args.rom,bios=args.bios,
               inputs=script,output=target,frames=frames+4,reference=None,shortcuts=False,
               save=None,resume=current,overlay=args.overlay,expect_save=False))
        new = position(bot,target)
        loading = new is None
        if loading:
            wait = root/f'{i}-wait.txt'
            wait.write_text('0 -\n',encoding='ascii')
            previous,target = target,root/f'step-{i}-ready'
            replay(argparse.Namespace(exe=args.exe,config=args.config,rom=args.rom,bios=args.bios,
                   inputs=wait,output=target,frames=93,reference=None,shortcuts=False,
                   save=None,resume=previous,overlay=args.overlay,expect_save=False))
            new = position(bot,target)
            require(new is not None, "Scene not yet playable")
        advance = {'UP':pos.y-new.y, 'DOWN':new.y-pos.y,
                   'RIGHT':new.x-pos.x, 'LEFT':pos.x-new.x}[direction]
        changed = loading or new.actor != pos.actor or abs(advance) > frames*4+10
        if not changed:
            if advance < 2:
                blocked.append(direction)
            elif not args.attack and 0.6 < advance/frames < 3.5:
                memory['speed'][direction] = round((rate+advance/frames)/2,3)
        memory['trials'].append(dict(step=i,button=direction,frames=frames,position=[new.x,new.y],
                                     advance=advance,transition=changed))
        print(i,direction,frames,new,flush=True)
        (root/'learning.json').write_text(json.dumps(memory,indent=2))
        if changed:
            break
        pos,current = new,target


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--target',type=int,nargs=2,required=True)
    cli.add_argument('--steps',type=int,default=10)
    cli.add_argument('--learn',type=Path)
    cli.add_argument('--overlay',type=Path)
    cli.add_argument('--attack',action='store_true')
    run(cli.parse_args())
