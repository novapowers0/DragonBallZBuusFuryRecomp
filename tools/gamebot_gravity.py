"""Follow the moving opponent in the gravity room, which has no health HUD."""
import argparse
import json
from pathlib import Path
from gamebot_route import ROOT, load_bot, position, replay, require
from gamebot_fight import enemies


def pursuit(bot, player, foe, previous=None):
    x,y = foe
    if previous:
        # Estimate a short lead, bounded in case the opponent changed direction.
        x += max(-12,min(12,x-previous[0]))
        y += max(-12,min(12,y-previous[1]))
    dx,dy = abs(x-player.x),abs(y-player.y)
    direction = bot.acercar(player,(x,y),1)
    if direction == '-':
        return '0 A\n5 -\n',12
    if max(dx,dy) <= 30:
        return f'0 {direction}\n2 {direction}+A\n7 {direction}\n',12
    if min(dx,dy)>18:
        direction = ('RIGHT' if x>player.x else 'LEFT')+'+'+('DOWN' if y>player.y else 'UP')
    frames = min(42,max(16,int(max(dx,dy)/2)))
    return f'0 {direction}\n4 -\n8 {direction}\n{frames-6} {direction}+A\n{frames-1} -\n',frames


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT) and 1 <= args.steps <= 60,'Invalid output or budget')
    out.mkdir(parents=True,exist_ok=False)
    bot = load_bot(args.bot)
    current = args.start
    history = []
    previous = None
    opts = {k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
    for step in range(args.steps):
        player = position(bot,current)
        targets = enemies(current)
        if not player or player.actor != 33807372 or len(targets)!=1:
            break
        foe = targets[0]
        observation = [player.x,player.y,*foe]
        if len(history)>=2 and all(r['positions']==observation for r in history[-2:]):
            break
        keys,frames = pursuit(bot,player,foe,previous)
        script = out/f'move-{step}.txt'
        script.write_text(keys,encoding='ascii',newline='\n')
        dest = out/f'move-{step}'
        replay(argparse.Namespace(**opts,inputs=script,frames=frames,output=dest,
               reference=None,shortcuts=False,save=None,resume=current,expect_save=False))
        history.append(dict(folder=dest.name,positions=observation,frames=frames))
        (out/'pursuit.json').write_text(json.dumps(history,indent=2))
        previous,current = foe,dest
    print('Review final scene:',current)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output','overlay'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--steps',type=int,default=12)
    run(cli.parse_args())
