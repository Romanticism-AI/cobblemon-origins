"""Prepare an exact native Moraine physical loop plan, without editing the world."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'continental'))
from galespine_lee_spall import records,payload,walk
from offline_anvil import parse_chunk

HOSTED='1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b'
REGION='beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'
PROOF='4fbfebe8fa75cf8df6319f8632ade6673d6f60bc6e4956090d04b5c26876029a'
FILE='region/r.-4.-3.mca'
WORLD='ORIGINS-Private-Rehearsal'
START=(-1792,96,-1128)
ANCHOR=(-1792,91,-1120)
OLD_IN=(-1791,84,-1105)
OLD_OUT=(-1786,81,-1110)
RUNNER=(-1772,81,-1055)

def exact(raw,want):
    if sha256(raw).hexdigest()!=want:
        raise ValueError('exact Moraine source or terrain mismatch')
    return raw

def axis(nodes):
    rows=[]
    for (x,y,z),(a,b,c) in zip(nodes,nodes[1:]):
        n=abs(a-x)+abs(c-z)
        if not n or x!=a and z!=c:
            raise ValueError('expected an axis-steered Moraine lane')
        rows.extend((x+(a-x)*i//n,round(y+(b-y)*i/n),z+(c-z)*i//n) for i in range(n))
    return rows+[nodes[-1]]

def joined(*legs):
    if any(a[-1]!=b[0] for a,b in zip(legs,legs[1:])):
        raise ValueError('Moraine has disconnected routing interfaces')
    return [p for leg in legs[:-1] for p in leg[:-1]]+legs[-1]

def build(source,proof):
    exact(source.read_bytes(),HOSTED)
    evidence=json.loads(exact(proof.read_bytes(),PROOF))
    for tag,q in [('prior_shelf_join',START),('existing_anchor',ANCHOR),('entry_contact',OLD_IN),('return_contact',OLD_OUT)]:
        if tuple(evidence[tag])!=q:
            raise ValueError('Canonical signed Moraine location changed')
    with ZipFile(source) as z:
        raw=exact(z.read(WORLD+'/'+FILE),REGION)
    blocks={}
    for key,packet in records(raw).items():
        cx,cz=-128+key%32,-96+key//32
        if -117<=cx<=-108 and -74<=cz<=-65:
            for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items():
                blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    start=walk(blocks,START,ANCHOR)
    road=walk(blocks,ANCHOR,OLD_IN)
    back=walk(blocks,OLD_OUT,ANCHOR)
    if (len(start),len(road),len(back))!=(11,17,17):
        raise ValueError('exact outdoor contact paths changed')
    interior=[(-1791,84,z) if z<-1085 else (-1791,83,z) if z<-1083 else (-1791,82,z)
              for z in range(-1105,-1074)]
    connector=[(-1791,82,-1075),(-1790,82,-1075)]
    settling=[(-1790,82 if z<-1068 else 81,z) for z in range(-1075,-1054)]
    vault=axis([settling[-1],RUNNER])
    separated=axis([RUNNER,(-1763,81,-1055),(-1763,81,-1110),OLD_OUT])
    out,ret=joined(start,road,interior,connector,settling,vault),joined(separated,back,[*reversed(start)])
    hazards={'lava','water','powder_snow','magma_block','fire','soul_fire'}
    if set(out[27:-1])&set(separated[1:]):
        raise ValueError('distinct exit intersects the protected interior entrance route')
    for path in (out,ret):
        for x,y,z in path:
            if blocks.get((x,y-1,z),'water') in hazards or any((x,y+i,z) in blocks for i in [0,1]):
                raise ValueError(f'unsafe authored tread {(x,y,z)}')
        for (x,y,z),(a,b,c) in zip(path,path[1:]):
            if abs(x-a)+abs(z-c)!=1 or abs(y-b)>1 or (x,min(y,b)+2,z) in blocks or (a,min(y,b)+2,c) in blocks:
                raise ValueError(f'unsafe one-block transition from {(x,y,z)} to {(a,b,c)}')
    return [[(x,y,z,blocks[x,y-1,z]) for x,y,z in p] for p in (out,ret)]

if __name__=='__main__':
    a,b,c=map(Path,sys.argv[1:])
    with c.open('x') as f:
        json.dump(build(a,b),f)
