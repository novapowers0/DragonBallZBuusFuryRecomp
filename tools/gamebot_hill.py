"""Train Son Gohan west of the ship. Keep only victories followed by a safe retreat."""
import argparse
import json
from pathlib import Path

from check_release import ROOT, require
from gamebot_bridge import script
from gamebot_fight import enemies, health, level_window
from gamebot_route import load_bot, position, replay


def assault(pause, pace):
    return [('LEFT',84),('-',pause),('UP+LEFT',46),('LEFT',62),('DOWN',23)] + [
        ('LEFT+A',5),('LEFT',pace-5)] * (192//pace) + [('-',36)]


def safe(point, hp, count):
    return bool(point and point.actor == 33807372 and abs(point.x-40)<1 and
                abs(point.y-268)<1 and not count and hp>10)


def run(args):
    out=args.output.resolve()
    require(not out.is_relative_to(ROOT) and 1<=args.rounds<=60,'Invalid output or budget')
    bot=load_bot(args.bot)
    options={k:getattr(args,k) for k in ('exe','rom','bios','config','overlay')}
    here=args.start.resolve()
    require(safe(position(bot,here),health(here),len(enemies(here))),'Expected the east exit')
    out.mkdir(parents=True,exist_ok=False)
    history=[]
    moves=[(45,11),(60,12),(65,10),(80,9),(52,14),(70,13),(54,8),(90,12)]
    for turn in range(args.rounds):
        attempts=[]
        def play(name,source,steps):
            folder=out/name
            keys,frames=script(steps)
            inputs=folder.with_suffix('.txt')
            inputs.write_text(keys,encoding='ascii',newline='\n')
            replay(argparse.Namespace(**options,inputs=inputs,frames=frames,output=folder,
                   reference=None,shortcuts=False,save=None,resume=source,expect_save=False))
            p=position(bot,folder)
            hp=health(folder)
            count=len(enemies(folder))
            level=level_window(folder)
            attempts.append(dict(path=name,hp=hp,count=count,level=level))
            return folder,p,hp,count,level

        accepted=None
        for i,move in enumerate(moves):
            key=f'r{turn:02d}-{i}'
            path,p,hp,count,level=play(key,here,assault(*move))
            if not p or p.actor!=33741836 or hp<=10:
                continue
            if not level and count>=4:
                path,p,hp,count,level=play(key+'-fight',path,[('DOWN+A',5),('DOWN',7)]*18+[('-',88)])
            if not p or p.actor!=33741836 or hp<=10 or count>=4:
                continue
            if not level and count and p.y>138:
                target=min(enemies(path),key=lambda xy: abs(xy[0]-p.x)+abs(xy[1]-p.y))
                dx=target[0]-p.x
                if target[1]<p.y and abs(dx)<58:
                    align=[('RIGHT' if dx>0 else 'LEFT',max(1,round(abs(dx)/1.7)))]
                    path,p,hp,count,level=play(key+'-north',path,align+[
                        ('UP+A',5),('UP',7)]*16+[('-',115)])
                    if not p or p.actor!=33741836 or hp<=10 or count>=4:
                        continue
            if not level and count==2 and 165<=p.y<=205 and 140<p.x<225:
                target=min(enemies(path),key=lambda xy:abs(xy[1]-p.y))
                if target[0]>p.x and abs(target[1]-p.y)<18:
                    path,p,hp,count,level=play(key+'-sweep',path,[('RIGHT+A',5),('RIGHT',7)]*18+[('-',95)])
                    if not p or p.actor!=33741836 or hp<=10:
                        continue
            if not level and count==1 and p.y>165:
                x,y=enemies(path)[0]
                if abs(x-p.x)<12 and 40<p.y-y<110:
                    path,p,hp,count,level=play(key+'-rush',path,[
                        ('UP',round((p.y-y)/1.44))]+[('UP+A',5),('UP',7)]*16+[('-',85)])
                    if not p or p.actor!=33741836 or hp<=10:
                        continue
            if not level and not count and 246<p.x<315 and p.y<90:
                back,pt,h,c,box=play(key+'-return',path,[
                    ('DOWN',round((95-p.y)/1.414)),('RIGHT',130),('-',75)])
                if not box and safe(pt,h,c):
                    accepted=dict(path=back.name,level=False,hp=h,move=move)
                    here=back
                    moves.insert(0,moves.pop(i))
                    break
            if not level and count==1 and p.x<220 and 110<p.y<190 and enemies(path)[0][0]>265:
                path,p,hp,count,level=play(key+'-east',path,[
                    ('DOWN',max(1,round((181-p.y)/1.414)))] + [('RIGHT+A',5),('RIGHT',7)]*23+[('-',110)])
                if not p or p.actor!=33741836 or hp<=10:
                    continue
            if not level and count==1 and 215<p.x<270 and 160<p.y<198:
                x,y=enemies(path)[0]
                if x>p.x+35 and abs(y-p.y)<15:
                    path,p,hp,count,level=play(key+'-chase',path,[
                        ('RIGHT',25)]+[('RIGHT+A',5),('RIGHT',7)]*21+[('-',80)])
                    if not p or p.actor!=33741836 or hp<=10:
                        continue
            if not level and not count and 230<p.x<315 and 145<p.y<216:
                back,pt,h,c,box=play(key+'-clear',path,[
                    ('UP',round((p.y-95)/1.414)),('RIGHT',106 if p.x>285 else 150),('-',85)])
                if not box and safe(pt,h,c):
                    accepted=dict(path=back.name,level=False,hp=h,move=move)
                    here=back
                    moves.insert(0,moves.pop(i))
                    break
            if not level and (hp<max(11,health(here)-10) or p.y>138):
                continue
            dismiss=[('-',75),('A',5),('-',90),('A',5),('-',8)] if level else []
            for j,(up,right,down) in enumerate(((52 if p.y>115 else 22,160,32),(29,165,33),(max(25,round((p.y-48)/1.4)),165,36))):
                back,pt,h,c,box=play(key+f'-exit{j}',path,dismiss+[
                    ('UP',up),('RIGHT',right),('DOWN',down),('RIGHT',110),('-',75)])
                # Some enemies disappear before the level message opens.
                if box and not level and pt and pt.actor==33741836:
                    level=True
                    dismiss=[('-',120),('A',5),('-',95),('A',5),('-',8)]
                    back,pt,h,c,box=play(key+f'-dismiss{j}',back,dismiss+[
                        ('UP',up),('RIGHT',right),('DOWN',down),('RIGHT',110),('-',75)])
                if pt and pt.actor==33741836 and 245<pt.x<300 and pt.y<64 and h>10:
                    back,pt,h,c,box=play(key+f'-bend{j}',back,[
                        ('DOWN',round((95-pt.y)/1.414)),('RIGHT',130),('-',75)])
                if pt and pt.actor==33741836 and 300<pt.x<355 and pt.y<92 and h>10:
                    back,pt,h,c,box=play(key+f'-turn{j}',back,[
                        ('DOWN',round((102-pt.y)/1.4)),('RIGHT',100),('-',75)])
                if pt and pt.actor==33741836 and 300<pt.x<380 and 110<=pt.y<=146 and h>10:
                    back,pt,h,c,box=play(key+f'-rise{j}',back,[
                        ('UP',round((pt.y-95)/1.414)),('RIGHT',90),('-',65)])
                if pt and pt.actor==33741836 and pt.x>355 and 80<pt.y<110 and h>10:
                    back,pt,h,c,box=play(key+f'-cross{j}',back,[('RIGHT',65),('-',65)])
                if pt and pt.actor==33807372 and 41<=pt.x<=130 and abs(pt.y-268)<1 and not c:
                    back,pt,h,c,box=play(key+f'-align{j}',back,[
                        ('LEFT',round((pt.x-40)/1.414)),('-',18)])
                if not box and safe(pt,h,c) and (level or h>=max(11,health(here)-10)):
                    accepted=dict(path=back.name,level=level,hp=h,move=move)
                    here=back
                    moves.insert(0,moves.pop(i))
                    break
            if accepted:
                break
        history.append(dict(attempts=attempts,accepted=accepted))
        (out/'training.json').write_text(json.dumps(history,indent=2))
        print(turn,accepted,flush=True)
        if not accepted:
            break


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('bot','start','exe','rom','bios','config','output','overlay'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--rounds',type=int,default=5)
    run(cli.parse_args())
