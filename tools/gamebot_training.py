"""Generate and run bounded training rounds by the east district bridge."""
import argparse
import json
from pathlib import Path
from check_release import ROOT, require
from gamebot_route import position, load_bot
from gamebot_fight import enemies, health, level_window
from replay_route import run as replay


def cycles(count, dismiss=0):
    require(1 <= count <= 12 and 0 <= dismiss <= 12, 'Invalid training budget')
    # Sprint east, come back and approach the bandits from the right.
    # Eight short taps cover the interval when they line up at the exit.
    events = []
    frame = 0

    def hold(button, frames):
        nonlocal frame
        events.append(f'{frame} {button}\n')
        frame += frames

    for _ in range(dismiss):
        hold('A',5)
        hold('-',43)
    for _ in range(count):
        hold('RIGHT',5)
        hold('-',4)
        hold('RIGHT',65)
        hold('-',95)
        hold('LEFT',49)
        hold('-',56)
        for _ in range(8):
            hold('LEFT+A',5)
            hold('LEFT',7)
        hold('-',64)
    return ''.join(events),frame


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT),'Use a private output folder')
    bot = load_bot(args.bot)
    current = args.start
    history = []
    require(1 <= args.rounds <= 12 and 1 <= args.batch <= 12,'Invalid training budget')
    out.mkdir(parents=True,exist_ok=False)
    for i in range(args.rounds):
        pt = position(bot,current)
        require(pt and pt.actor==33803956 and 345 <= pt.x <= 418 and abs(pt.y-220)<2,
                'Expected the cleared bridge exit')
        require(not enemies(current) and health(current)>4,'Check field and health before training')
        script,frames = cycles(args.batch,6 if level_window(current) else 0)
        inputs = out/f'round-{i}.txt'
        inputs.write_text(script,encoding='ascii',newline='\n')
        dest = out/f'round-{i}'
        options = {k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
        replay(argparse.Namespace(**options,inputs=inputs,frames=frames,output=dest,
               reference=None,shortcuts=False,save=None,resume=current,expect_save=False))
        pos = position(bot,dest)
        record = dict(folder=dest.name,frames=frames,level_message=level_window(dest),
                      health=health(dest),enemies=len(enemies(dest)),position=[pos.x,pos.y] if pos else None)
        history.append(record)
        (out/'training.json').write_text(json.dumps(history,indent=2))
        print(record,flush=True)
        if record['level_message'] or record['enemies'] or record['health']<=4:
            break
        current = dest


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--overlay',type=Path)
    cli.add_argument('--rounds',type=int,default=3)
    cli.add_argument('--batch',type=int,default=1)
    run(cli.parse_args())
