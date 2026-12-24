"""Bounded Junior Division bouts using GameBot and frame observations."""
import argparse
from pathlib import Path
import json
from gamebot_route import ROOT, load_bot, position, replay, require
from gamebot_fight import enemies, level_window, health
from check_release import png


def combo(direction,count):
    require(direction in ('LEFT','RIGHT','UP','DOWN') and 1 <= count <= 55,'Invalid combo')
    keys = ''.join(f'{12*i} {direction}+A\n{12*i+5} {direction}\n' for i in range(count))
    return keys+f'{12*count} -\n',12*count+80


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT) and 1 <= args.steps <= 60,'Invalid output or budget')
    out.mkdir(parents=True,exist_ok=False)
    bot = load_bot(args.bot)
    current = args.start
    history = []
    opts = {k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
    for step in range(args.steps):
        player = position(bot,current)
        targets = enemies(current)
        hp = health(current)
        if not player or player.actor!=33807372:
            break
        if not (180 <= player.x <= 520 and 180 <= player.y <= 530):
            break
        intro = abs(player.x-348)<3 and abs(player.y-333)<3
        x,y = targets[0] if len(targets)==1 else (None,None)
        if not targets and hp==0 and not any(png(current/'last.png',240)):
            action,keys,frames = 'fade','0 -\n',210
        elif len(targets)!=1:
            break
        elif hp==0 and intro and abs(y-398)<5:
            action,keys,frames = 'intro','0 -\n',80
        elif hp<5:
            break
        elif level_window(current):
            action = 'advance'
            keys = ''.join(f'{48*i} A\n{48*i+5} -\n' for i in range(6))
            frames = 288
        elif intro and abs(y-398)<20:
            action = 'opening'
            keys,frames = combo('DOWN',52)
        else:
            action = bot.acercar(player,(x,y),1)
            if action=='-':
                action = 'UP'
            keys,frames = combo(action,19)
        script = out/f'move-{step}.txt'
        script.write_text(keys,encoding='ascii',newline='\n')
        dest = out/f'move-{step}'
        replay(argparse.Namespace(**opts,inputs=script,frames=frames,output=dest,
               reference=None,shortcuts=False,save=None,resume=current,expect_save=False))
        history.append(dict(folder=dest.name,positions=[player.x,player.y,x,y],
                            health=hp,action=action,frames=frames))
        (out/'bouts.json').write_text(json.dumps(history,indent=2))
        current = dest
        if len(history)>=3 and all(row['positions']==history[-1]['positions']
                                   for row in history[-3:]):
            break
    print('Review final scene:',current)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output','overlay'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--steps',type=int,default=12)
    run(cli.parse_args())
