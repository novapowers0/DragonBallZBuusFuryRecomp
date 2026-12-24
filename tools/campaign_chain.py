"""Verify consecutive campaign saves, never substituting later fixture saves."""
import argparse
import json
from pathlib import Path

from check_release import ROOT, require
from replay_route import digest
from satan_route import ROUTES_BY_MODE, routes_for, run as verify_segment

# Only the longer circus route reaches the save required for the flight.
SEGMENTS = tuple((mode, *ROUTES_BY_MODE[mode][1:]) for mode in
                 ('mission','circus','flight','tournament','forest','gravity'))


TOURNAMENT = ('junior','lookout','karin')


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), 'Keep campaign evidence outside source')
    current = args.save.resolve(strict=True)
    routes = routes_for(digest(args.overlay)) if args.overlay else ROUTES_BY_MODE
    segments = SEGMENTS
    if getattr(args,'through_hill',False):
        require('gohan85' in routes,'Mountain training requires es-ES v8')
        segments = tuple((key,*routes[key][1:]) for key in
                         ('training70','summit','ship','gohan70','gohan77','gohan85','inside'))
    elif getattr(args,'through_ship',False):
        require('ship' in routes,'Ship route requires es-ES v7 or v8')
        segments = tuple((key,*routes[key][1:]) for key in ('training70','summit','ship'))
    elif getattr(args,'through_gate',False):
        require('open_forest' in routes,'Forest route requires es-ES v7 or v8')
        segments = tuple((key,*routes[key][1:]) for key in ('training70','open_forest'))
    elif getattr(args,'through_prelims',False):
        segments += (('prelims', *ROUTES_BY_MODE['prelims'][1:]),)
    else:
        endings = TOURNAMENT + ('babidi',)
        for index,name in enumerate(endings):
            if getattr(args,'through_'+name,False):
                require(name in routes,'Babidi route requires es-ES v6')
                segments += tuple((key, *routes[key][1:]) for key in endings[:index+1])
                break
    source = digest(current)
    index = next((i for i, (_,start,_) in enumerate(segments) if source==start),None)
    require(index is not None, 'No route for this starting save')
    out.mkdir(parents=True, exist_ok=False)
    report = []
    for mode, start, end in segments[index:]:
        require(digest(current)==start,'Broken save chain')
        folder = out/mode
        flags = {name: mode == name for name in routes}
        opts = {name:getattr(args,name) for name in ('exe','config','rom','bios','overlay')}
        verify_segment(argparse.Namespace(**opts,**flags,save=current,
                                          output=folder,audit=None))
        proof = json.loads((folder/'summary.json').read_text())
        require(digest(current)==start,'Previous save changed')
        if end is not None:
            current = folder/'restart'/'run.sav'
            require(digest(current)==end,'Reload did not preserve the new save')
        report.append(dict(segment=mode,source=start,result=end,
                           frames=sum(item['frames'] for item in proof.values()),
                           summary=digest(folder/'summary.json')))
        # Persist only whole, verified segments if a later one fails.
        temp = out/'progress.tmp'
        temp.write_text(json.dumps(report,indent=2))
        temp.replace(out/'progress.json')
    print('PASS',len(report),'segments, last save',current)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('exe','rom','config','bios','overlay','save','output'):
        cli.add_argument('--'+name,required=True,type=Path)
    ending = cli.add_mutually_exclusive_group()
    ending.add_argument('--through-hill',action='store_true',help='Train Gohan and save inside the ship with v8')
    ending.add_argument('--through-ship',action='store_true',help='Train Goku and follow Gohan to the ship')
    ending.add_argument('--through-gate',action='store_true',help='From the forest save, train and return to unlock the gate')
    ending.add_argument('--through-babidi',action='store_true',help='Verify the pursuit and landing with v6')
    ending.add_argument('--through-karin',action='store_true',help='Return to Papaya Island with the bean')
    ending.add_argument('--through-lookout',action='store_true',help='Continue through the save at the Lookout')
    ending.add_argument('--through-junior',action='store_true',help='Continue through the Junior Division')
    ending.add_argument('--through-prelims',action='store_true',
                     help='Continue from the park without writing another save')
    run(cli.parse_args())
