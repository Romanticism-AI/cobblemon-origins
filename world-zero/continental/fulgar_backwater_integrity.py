"""Dry-only signed plan for one separate Fulgar still-water rehearsal."""
import argparse,json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from fulgar_backwater import REGION, RESOURCE_FEET, RESOURCE_LENS, EAST, TERRAIN, SOURCE
from fulgar_backwater_wet import read_wet
from galespine_lee_spall import records,payload

PINS=(
    (TERRAIN,SOURCE),
    ('a2e14cefd49f84667f3f1164e2ea66d8602b9965a3f67ced6070ed372ce5e37f','7fcc1f561253305a9a625e765e822c21a2a774af53c73c769341521b241a32db'),
    ('df4f0489462dee84c24160ee9c4c4b119c5a5d64f16456791f2dbed53668cc57','16ebdac15a31689919fbafbde46102a9816a2f9104a988505239abc866c640a1'),
)
def sha(b):return sha256(b).hexdigest()
def signed(path,pin):
    if sha(path.read_bytes())!=pin[0]:raise ValueError('wrong exact archive')
    with ZipFile(path) as z:
        if len(z.namelist())!=len(set(z.namelist())):raise ValueError('duplicate member')
        r=z.read(REGION)
    if sha(r)!=pin[1]:raise ValueError('wrong exact region')
    return r

def plan(base,dry,wet):
    _,d,w=[signed(path,pin) for path,pin in zip((base,dry,wet),PINS)]
    d,w=records(d),records(w)
    if d.keys()!=w.keys():raise ValueError('chunk set changed')
    absolute={}
    for k,b in sorted(w.items()):
        x,z=96+k%32,32+k//32
        _,after=read_wet(payload(b),x,z)
        absolute.update({(16*x+a,y,16*z+c):m for (a,y,c),m in after.items()})
    changed={k for k in d if d[k]!=w[k]}
    if len(changed)!=12:raise ValueError('wrong changed chunk count')
    water=[]
    for k in sorted(changed):
        x,z=96+k%32,32+k//32
        _,before=read_wet(payload(d[k]),x,z)
        _,after=read_wet(payload(w[k]),x,z)
        added={p:m for p,m in after.items() if p not in before}
        if after!=before|added or set(added.values())!={'minecraft:water'}:raise ValueError('dry solids changed')
        water.extend((16*x+a,y,16*z+c) for a,y,c in added)
    if len(water)!=1236:raise ValueError('wrong source count')
    witnesses=[]
    for l in (RESOURCE_FEET,EAST):
        x,y,z=l
        states=[absolute.get((x,y+i,z),'minecraft:air') for i in (-1,0,1,2)]
        if states[0] in ('minecraft:air','minecraft:water') or states[1:]!=['minecraft:air']*3:
            raise ValueError('dry support or headroom absent')
        witnesses.extend((x,y+i,z,s) for i,s in zip((-1,0,1,2),states))
    if absolute[RESOURCE_LENS]!='minecraft:moss_block':raise ValueError('resource host changed')
    witnesses.append((*RESOURCE_LENS,'minecraft:moss_block'))
    border=set()
    for x,y,z in water:
        for p in ((x-1,y,z),(x+1,y,z),(x,y-1,z),(x,y,z-1),(x,y,z+1)):
            s=absolute.get(p,'minecraft:air')
            if s=='minecraft:air':raise ValueError('uncontained source edge')
            if s!='minecraft:water':border.add((*p,s))
    return dict(schema='origins/fulgar-backwater-still-water-dry-plan/1',base=PINS[0],dryControl=PINS[1],
        wet=PINS[2],replaceOnly=[REGION],sourceStates=[(*p,'minecraft:water[level=0]') for p in sorted(water)],
        containedEdges=sorted(border),dryWitnesses=witnesses,queuedTicksInitially=False,nativeProof=False,
        phases=['loaded-before','ordinary-ticks-100','reload-and-loaded-after','clean-stop-full-state-readback'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('control',type=Path)
    p.add_argument('wet',type=Path);p.add_argument('destination',type=Path);a=p.parse_args()
    out=plan(a.base,a.control,a.wet)
    with a.destination.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
