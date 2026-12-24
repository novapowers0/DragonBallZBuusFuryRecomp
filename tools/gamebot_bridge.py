"""Train at the East District bridge, retaining only verified clearings."""
import argparse
import json
from pathlib import Path
from check_release import ROOT, require
from gamebot_route import load_bot, position, replay
from gamebot_fight import enemies, health, level_window


def pattern(x, pause, pace):
    # Adjust the exit run to the player's actual position on the bridge.
    run = max(40, min(90, 65 + round((370-x)/1.375)))
    return [('RIGHT',run),('-',95),('LEFT',49),('-',pause)] + [
        ('LEFT+A',4),('LEFT',pace-4)] * (200//pace) + [('-',25)]


def script(steps):
    frame = 0
    lines = []
    for key,hold in steps:
        require(hold > 0,'Invalid movement duration')
        lines.append(f'{frame} {key}\n')
        frame += hold
    return ''.join(lines), frame


def finish(p, foe):
    dx,dy = foe[0]-p.x,foe[1]-p.y
    if abs(dx)>=abs(dy):
        direction = 'LEFT' if dx<0 else 'RIGHT'
        back = []
    else:
        direction = 'UP' if dy<0 else 'DOWN'
        back = [('DOWN' if dy<0 else 'UP',4),('-',12)]
    if max(abs(dx),abs(dy))<=21:
        return [(direction+'+A',4),('-',4)] + [('A',5),('-',5)]*10 + [('-',25)]
    return [(direction,4)] + [('A',5),('-',6)]*7 + [('-',25)] + back


def align(p):
    moves = []
    for delta,positive,negative in ((220-p.y,'DOWN','UP'),(376-p.x,'RIGHT','LEFT')):
        if abs(delta) >= (2 if positive=='DOWN' else 34):
            moves.extend([(positive if delta>0 else negative,round(abs(delta)/1.375)+1),('-',10)])
    return moves


def train(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT) and 1 <= args.rounds <= 60,'Invalid output or budget')
    out.mkdir(parents=True,exist_ok=False)
    bot = load_bot(args.bot)
    options = {k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
    current = args.start
    history = []
    choices = [(47,10),(48,10),(49,10),(46,12),(50,8),(45,16),(50,12),(44,9)]
    for turn in range(args.rounds):
        pt = position(bot,current)
        require(pt and pt.actor==33803956 and 340<=pt.x<=420 and abs(pt.y-220)<2,
                'Expected the cleared bridge exit')
        require(not enemies(current) and health(current)>10,'Check field and health')
        attempts = []
        def attempt(path,source,steps):
            keys,frames = script(steps)
            inputs = path.with_suffix('.txt')
            inputs.write_text(keys,encoding='ascii',newline='\n')
            replay(argparse.Namespace(**options,inputs=inputs,frames=frames,output=path,
                   reference=None,shortcuts=False,save=None,resume=source,expect_save=False))
            p = position(bot,path)
            hp = health(path)
            count = len(enemies(path))
            level = level_window(path)
            attempts.append(dict(path=path.name,hp=hp,enemies=count,level=level))
            return p,hp,count,level

        best = None
        for pause,pace in choices:
            steps = pattern(pt.x,pause,pace)
            # Finish the bandit above the bridge without chasing him north.
            # Return to the lane for the next screen transition.
            if pace == 10:
                steps[0] = ('RIGHT',65)
                steps += [('UP',4)] + [('A',5),('-',6)]*5 + [('-',25),('DOWN',4),('-',12)]
            if level_window(current):
                steps = [('A',5),('-',43)]*6 + steps
            path = out/f'{turn}-{pause}-{pace}'
            p,hp,count,level = attempt(path,current,steps)
            if p and p.actor==pt.actor and not level and count==1 and hp>=health(current)-4 and abs(p.y-220)<55:
                # A survivor can approach during the pickup animation.
                # Turn to face him and punch in place, keeping the lane.
                extra = finish(p,enemies(path)[0])
                follow = out/(path.name+'-finish')
                p,hp,count,level = attempt(follow,path,extra)
                path = follow
            if (p and p.actor==pt.actor and not level and not count and hp>10
                    and 300<p.x<450 and 155<p.y<285 and align(p)):
                lane = out/(path.name+'-align')
                p,hp,count,level = attempt(lane,path,align(p))
                path = lane
            if p and p.actor==pt.actor and level and hp>10:
                best = hp,path,(pause,pace),True
                break
            if not p or p.actor!=pt.actor or hp<=10 or count:
                continue
            if 340<=p.x<=420 and abs(p.y-220)<2:
                if best is None or hp>best[0]:
                    best = hp,path,(pause,pace),level
                if hp>=health(current)-2:
                    break
        if best:
            hp,current,move,level = best
            choices.remove(move)
            choices.insert(0,move)
        history.append(dict(attempts=attempts,accepted=current.name if best else None))
        (out/'training.json').write_text(json.dumps(history,indent=2))
        print(turn,current.name,flush=True)
        if not best or level:
            break


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output','overlay'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--rounds',type=int,default=5)
    train(cli.parse_args())
