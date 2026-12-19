"""Bind a possible walking replay to the exact original and optional Stormlee Anvil."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'zapdos'))
from stormlee_first_bank import PAD, REGION, scene, records, stance_graph, walk, reconstruct

HOST='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION_SHA='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
BANK='240a3efe777ef569cfbfa7287aba9df90b36e19f055846ea9e2cfb1beff46ffc'


def pin(p,sha):
    if sha256(p.read_bytes()).hexdigest()!=sha:
        raise ValueError('unreviewed Stormlee route operand')


def qualify(host,overlay):
    pin(host,HOST)
    pin(overlay,BANK)
    with ZipFile(host) as z: orig=z.read('ORIGINS-Private-Rehearsal/'+REGION)
    if sha256(orig).hexdigest()!=REGION_SHA:
        raise ValueError('unexpected unchanged Stormlee region')
    with ZipFile(overlay) as z: native=z.read(REGION)
    before,after=scene(records(orig)),scene(records(native))
    if any(after.get(p)!=block for p,block in before.items()):
        raise ValueError('candidate alters original local terrain')
    original_columns={x[::2] for x in before}
    g=stance_graph(after)
    prev,dist=walk(after,g,PAD)
    choices=[]
    for end,d in dist.items():
        if not 110<=d<=152 or end[::2] in original_columns:continue
        route=reconstruct(prev,end)
        enter=next((i for i,x in enumerate(route) if x[::2] not in original_columns),None)
        if enter is None or len(route)-enter<14 or any(x[::2] in original_columns for x in route[enter:]):continue
        segment=route[enter-1:]
        if any(gap not in (-1,0,1) for gap in (b[1]-a[1] for a,b in zip(segment,segment[1:]))):continue
        changes=sum(a[1]!=b[1] for a,b in zip(segment,segment[1:]))
        choices.append((-len(segment),changes,end,segment,d))
    if not choices:
        raise ValueError('no revisitable meaningful bank route from the existing road')
    _,_,end,segment,full=min(choices)
    rows=[[x,y,z,after[x,y-1,z]] for x,y,z in segment]
    return {'schema':'origins/stormlee-first-bank-walk-plan/1','host':HOST,'bank':BANK,
            'originalRegion':REGION_SHA,'candidateRegion':sha256(native).hexdigest(),
            'counts':{'native_walk_from_sanctuary_not_attempted':full,'segment':len(rows)-1},
            'cells':rows}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for label in ('host','overlay','output'):p.add_argument(label,type=Path)
    a=p.parse_args()
    with a.output.open('x') as f:
        json.dump(qualify(a.host,a.overlay),f,indent=2)
        f.write('\n')
