"""Read unchanged Thunderhead terrain in the exact reviewed private rehearsal."""
from hashlib import sha256
import json
from math import ceil,floor
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'continental'))
from galespine_lee_spall import records,payload,walk
from offline_anvil import parse_chunk
from thunderhead_array_l10 import ROAD,CONTACT,JOIN,MAIN,RETURN,ANCHORS,chain
from moraine_seam import cross
from moraine_campaign_plan import joined

HOSTED='1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b'
REGION='50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'
PROOF='c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a'
FILE='region/r.3.-2.mca'
WORLD='ORIGINS-Private-Rehearsal'

def exact(raw,want):
    if sha256(raw).hexdigest()!=want:
        raise ValueError('exact Thunderhead source or terrain mismatch')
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
    for tag,q in [('approach',ROAD),('old_road_contact',CONTACT),('first_new_foot',JOIN)]:
        if tuple(evidence[tag])!=q:
            raise ValueError('Canonical signed Thunderhead location changed')
    with ZipFile(source) as z:
        raw=exact(z.read(WORLD+'/'+FILE),REGION)
    blocks={}
    for key,packet in records(raw).items():
        cx,cz=96+key%32,-64+key//32
        if 118<=cx<=126 and -61<=cz<=-55:
            for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items():
                blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    signed=lambda pts:[(x,y,z) for (x,z),y in cross(pts).items()]
    ridge=signed(chain.MAIN[-2:])
    road=walk(blocks,ROAD,CONTACT)
    front=signed(MAIN)
    return_=signed(RETURN)
    merge=ANCHORS['restore']
    lower=front[:front.index(merge)+1]
    if set(front[front.index(merge)+1:-1])&set(return_[1:-1]):
        raise ValueError('Thunderhead return overlaps interior entry before merge')
    spout=[CONTACT,JOIN]
    out=joined(ridge,road,spout,front)
    ret=joined(return_,list(reversed(lower)),list(reversed(spout)),list(reversed(road)),list(reversed(ridge)))
    allowed={'andesite','tuff','snow_block','polished_tuff','calcite','polished_andesite'}
    for p in (out,ret):
        for x,y,z in p:
            if blocks.get((x,y-1,z)) not in allowed or any((x,y+i,z) in blocks for i in [0,1]):
                raise ValueError(f'unsafe known Thunderhead tread {(x,y,z)}')
        for (x,y,z),(a,b,c) in zip(p,p[1:]):
            if abs(x-a)+abs(z-c)!=1 or abs(y-b)>1 or (x,min(y,b)+2,z) in blocks or (a,min(y,b)+2,c) in blocks:
                raise ValueError(f'unsafe one-block transition from {(x,y,z)} to {(a,b,c)}')
            if b>y and not rise_has_clearance(blocks,(x,y,z),(a,b,c)):
                raise ValueError(f'potential head clipping on rise {(x,y,z)} to {(a,b,c)}')
    return [[(x,y,z,blocks[x,y-1,z]) for x,y,z in p] for p in (out,ret)]

if __name__=='__main__':
    a,b,c=map(Path,sys.argv[1:])
    with c.open('x') as f:
        json.dump(build(a,b),f)
