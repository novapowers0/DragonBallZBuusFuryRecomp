"""Try short combinations against a single opponent using both visible bars."""
import argparse
import json
from pathlib import Path
from check_release import ROOT, require, png
from gamebot_route import position, load_bot, replay
from gamebot_fight import enemies, health, distance, level_window


def rival_bar(folder):
    image = png(folder/'last.png',240)
    # A missing HUD is a scene transition. An empty bar can still mean
    # a few hit points remain because the meter rounds down.
    for y,colors in ((8,(198,198,198)),(15,(165,165,148))):
        for x,gray in zip((175,185,195),colors):
            offset = 3*(y*240+x)
            if image[offset:offset+3] != bytes([gray]*3):
                return None
    count = 0
    for x in range(162,222):
        offset = 3*(12*240+x)
        red,green,blue = image[offset:offset+3]
        count += red > max(green,blue)+35
    return count


def attack(direction,pace,frames):
    require(direction in ('LEFT','RIGHT','UP','DOWN') and 4<=pace<=32,'Invalid attack')
    keys = []
    for frame in range(0,frames,pace):
        keys.append(f'{frame} {direction}+A')
        release = frame+min(5,pace//2)
        if release<frames:
            keys.append(f'{release} {direction}')
    return '\n'.join(keys)+'\n'


def score(before,after,old_gap,new_gap):
    own,other = before
    life,rival = after
    if life <= 2:
        return -1000
    # Prefer trades which finish the fight before our own bar runs out.
    return (other-rival)*3 + (life-own)*5 + (min(old_gap,60)-min(new_gap,60))/20


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT) and 1<=args.steps<=100,'Invalid output or budget')
    bot = load_bot(args.bot)
    opts = {k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
    current = args.start
    history = []
    rewards = {8:0,12:0,16:0,6:0,24:0}
    if args.learn:
        saved = json.loads(args.learn.read_text())['rewards']
        require(set(saved)==set(map(str,rewards)),'Incompatible attack list')
        rewards = {pace:saved[str(pace)] for pace in rewards}
    out.mkdir(parents=True,exist_ok=False)
    for step in range(args.steps):
        player = position(bot,current)
        foes = enemies(current)
        before = health(current),rival_bar(current)
        if not player or len(foes)!=1 or before[0]<=2 or before[1] is None or level_window(current):
            break
        foe = foes[0]
        gap = distance(player,foe)
        direction = bot.acercar(player,foe,0)
        if direction == '-':
            direction = 'LEFT' if player.x>348 else 'RIGHT'
        trials = []
        for pace in sorted(rewards,key=rewards.get,reverse=True):
            frames = pace*(max(1,108//pace))
            dest = out/f'{step}-{pace}'
            script = dest.with_suffix('.txt')
            script.write_text(attack(direction,pace,frames),encoding='ascii',newline='\n')
            replay(argparse.Namespace(**opts,inputs=script,frames=frames,output=dest,
                   reference=None,shortcuts=False,save=None,resume=current,expect_save=False))
            p = position(bot,dest)
            remaining = enemies(dest)
            after = health(dest),rival_bar(dest)
            new_gap = distance(p,remaining[0]) if p and len(remaining)==1 else gap
            if after[1] is None:
                # Preserve the cutscene for review without treating it as a win.
                trials.append(dict(folder=dest.name,pace=pace,bars=after,score=None))
                break
            value = score(before,after,gap,new_gap)
            trials.append(dict(folder=dest.name,pace=pace,bars=after,score=value))
            rewards[pace] = round(.7*rewards[pace]+.3*max(-30,value),3)
            if value>=3 or (after[0]>2 and after[1]==0):
                break
        transition = trials[-1]['score'] is None
        best = trials[-1] if transition else max(trials,key=lambda t:t['score'])
        if transition or best['score']>-1000:
            current = out/best['folder']
        history.append(dict(direction=direction,bars=before,trials=trials,selected=current.name))
        (out/'learning.json').write_text(json.dumps(dict(rewards=rewards,history=history,
            checkpoint=str(current)),indent=2))
        print(step,current.name,best['bars'],flush=True)
        if transition or best['score']<=-1000:
            break


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--overlay',type=Path)
    cli.add_argument('--learn',type=Path)
    cli.add_argument('--steps',type=int,default=10)
    run(cli.parse_args())
