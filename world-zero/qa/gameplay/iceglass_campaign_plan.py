"""Read unchanged Iceglass terrain in the exact reviewed private triple."""
from hashlib import sha256
import json
from math import ceil,floor
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'continental'))
from galespine_lee_spall import records,payload,walk,first_hit
from offline_anvil import parse_chunk
from iceglass_relay_canonical import TRUNK,BRANCHES,TAIL_LANE,ROOMS,OLD_ENTRY,OLD_RETURN,trace,world
from hangingwater_shelves import TRAIL,TAIL
from moraine_seam import cross
from moraine_campaign_plan import joined

HOSTED='b6f6a17bd9859bfedcb91e61ef183bced9d8f9f2b2946cb0e106cffb6ff1cedf'
REGION='332da3949280c72c376ff2d40099fed4b7e62112dbbd87a18eec02d8d8ac36e4'
PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'
FILE='region/r.-3.-4.mca'
WORLD='ORIGINS-Private-Rehearsal'
EARLY=TRAIL[-2]
CUES={
    'prism hood':(world(ROOMS['Prism Landing']),world((0,4,15)),'sea_lantern'),
    'west lens bay':(world((-4,0,24)),world((-6,3,24)),'sea_lantern'),
    'high relay ribs':(world(ROOMS['High Relay']),world((16,5,43)),'sea_lantern'),
    'cyan east return':(world((30,2,29)),world((28,3,29)),'sea_lantern'),
}
SIGHT_OFFSETS=((.5,.5,.5),(.5,.18,.5),(.5,.82,.5),(.82,.82,.82),(.18,.82,.18))

def exact(raw,want):
    if sha256(raw).hexdigest()!=want:
        raise ValueError('exact Iceglass source or terrain mismatch')
    return raw

def rise_has_clearance(blocks, start, end):
    """Static 0.60×1.80 center sweep; not a bot timing or collision verdict."""
    x,y,z=start
    a,b,c=end
    samples=((0,0),(.04,.42),(.10,.753),(.17,1.001),(.27,1.166),
             (.40,1.249),(.53,1.252),(.66,1.176),(.79,1.024),(1,1))
    for (p,r),(q,s) in zip(samples,samples[1:]):
        for i in range(17):
            lift=r+(s-r)*i/16
            d=p+(q-p)*i/16
            X,Y,Z=x+.5+(a-x)*d,y+lift,z+.5+(c-z)*d
            if any((u,v,w) in blocks
                   for u in range(floor(X-.3+1e-7),ceil(X+.3-1e-7))
                   for v in range(floor(Y+1e-7),ceil(Y+1.8-1e-7))
                   for w in range(floor(Z-.3+1e-7),ceil(Z+.3-1e-7))):
                return False
    return True


def build(source,proof):
    exact(source.read_bytes(),HOSTED)
    evidence=json.loads(exact(proof.read_bytes(),PROOF))
    for tag,q in [('old_route_anchor',TAIL),('old_entry_contact',OLD_ENTRY),('old_return_contact',OLD_RETURN)]:
        if tuple(evidence[tag])!=q:
            raise ValueError('Canonical signed Iceglass location changed')
    with ZipFile(source) as z:
        raw=exact(z.read(WORLD+'/'+FILE),REGION)
    blocks={}
    for key,packet in records(raw).items():
        cx,cz=-96+key%32,-128+key//32
        if -95<=cx<=-88 and -124<=cz<=-115:
            for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items():
                blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    ridge=[(x,y,z) for (x,z),y in cross(TRAIL[-2:]).items()]
    # Preserve the verified player-foot route over the private calving apron,
    # not a shortest path that coincidentally bypasses its direction cue.
    road=trace((TAIL,(-1456,131,-1923),(-1454,131,-1923),(-1454,131,-1922),
                (-1453,130,-1922),(-1453,129,-1921),(-1452,128,-1921),
                (-1452,127,-1920),(-1451,126,-1920),(-1451,125,-1919),
                (-1451,124,-1918),(-1451,124,-1916),(-1451,123,-1915),OLD_ENTRY))
    back=walk(blocks,OLD_RETURN,TAIL)
    if (len(ridge),len(road),len(back))!=(41,18,18):
        raise ValueError('exact exterior contacts or ridge changed')
    run=[world(q) for q in trace((*TRUNK,*BRANCHES[0][1:],*TAIL_LANE[1:]))]
    room=world(ROOMS['High Relay'])
    split=run.index(room)
    out=joined(ridge,road,[OLD_ENTRY,*run[:split+1]])
    ret=joined([*run[split:],OLD_RETURN],back,[*reversed(ridge)])
    if set(run[:split])&set(run[split+1:]):
        raise ValueError('distinct internal egress retraces the entrance')
    allowed={'andesite','tuff','cyan_terracotta','snow_block','polished_tuff','calcite','polished_andesite'}
    for p in (out,ret):
        for x,y,z in p:
            if blocks.get((x,y-1,z)) not in allowed or any((x,y+i,z) in blocks for i in [0,1]):
                raise ValueError(f'unsafe known Iceglass tread {(x,y,z)}')
        for (x,y,z),(a,b,c) in zip(p,p[1:]):
            if abs(x-a)+abs(z-c)!=1 or abs(y-b)>1 or (x,min(y,b)+2,z) in blocks or (a,min(y,b)+2,c) in blocks:
                raise ValueError(f'unsafe one-block transition from {(x,y,z)} to {(a,b,c)}')
            if b>y and not rise_has_clearance(blocks,(x,y,z),(a,b,c)):
                raise ValueError(f'potential head clipping on rise {(x,y,z)} to {(a,b,c)}')
    cues={}
    for name,(feet,target,material) in CUES.items():
        if feet not in out and feet not in ret or blocks.get(target)!=material:
            raise ValueError(f'Iceglass feature does not match: {name}')
        for off in SIGHT_OFFSETS:
            to=tuple(p+d for p,d in zip(target,off))
            eye=feet[0]+.5,feet[1]+1.62,feet[2]+.5
            if first_hit(blocks,eye,to)==target:
                cues[name]={'feet':feet,'target':target,'material':material,'aim':to}
                break
        else:
            raise ValueError(f'No unobstructed standing-eye cue at {name}')
    return {'sourceSha256':HOSTED,'regionSha256':REGION,'proofSha256':PROOF,
            'path': [[(x,y,z,blocks[x,y-1,z]) for x,y,z in p] for p in (out,ret)],'cues':cues}

if __name__=='__main__':
    a,b,c=map(Path,sys.argv[1:])
    with c.open('x') as f:
        json.dump(build(a,b),f)
