"""Rebuild one uninterrupted input route from the selected, verified checkpoints."""
import argparse
import json
from pathlib import Path
from check_release import ROOT, require
from replay_route import digest, trace, BUTTONS, verified_start


def collect(start, end, folders):
    identity = json.loads((start/'report.json').read_text())
    first = verified_start(start,identity)
    index = {}
    for folder in folders:
        for report in folder.rglob('report.json'):
            info = json.loads(report.read_text())
            if 'state' in info:
                index.setdefault(info['state'],[]).append(report.parent)
    last = verified_start(end,identity)
    steps = []
    current = end
    frame = last
    while frame > first:
        info = json.loads((current/'report.json').read_text())
        require(verified_start(current,identity)==frame and
                0 < info['frames'] == frame-info['start_frame'],'Broken frame chain')
        require('initial_state' in info,'Route crosses a clean boot')
        frame = info['start_frame']
        text = (current/'input.csv').read_text()
        keys = []
        for line in text.splitlines():
            t,mask = line.split(',')
            t = int(t)
            require(frame <= t < info['end_frame'],'Input outside segment')
            names = [name for i,name in enumerate(BUTTONS) if not int(mask,16)&(1<<i)]
            keys.append(f"{t-first} {'+'.join(names) or '-'}")
        require(keys and int(keys[0].split()[0])==frame-first and
                ''.join(trace(keys,first))==text,'Invalid or implicit opening input')
        steps.append(keys)
        previous = info['initial_state']
        if previous==identity['state']:
            require(frame==first,'Wrong start frame')
            break
        require(frame>first and previous in index,'Missing intermediate state')
        current = next((p for p in index[previous]
                        if json.loads((p/'report.json').read_text())['end_frame']==frame),None)
        require(current is not None,'No matching timestamp')
    require(steps and frame==first,'Empty or disconnected route')
    return [s for group in reversed(steps) for s in group],last-first


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('start','end','output'):
        cli.add_argument('--'+name,type=Path,required=True)
    cli.add_argument('--folders',nargs='+',type=Path,required=True)
    args = cli.parse_args()
    require(not args.output.resolve().is_relative_to(ROOT),'Review privately before integration')
    lines,frames = collect(args.start,args.end,args.folders)
    with args.output.open('x',encoding='ascii',newline='\n') as file:
        file.writelines(s+'\n' for s in lines)
    print(frames,'frames',len(lines),'events',digest(args.output))
