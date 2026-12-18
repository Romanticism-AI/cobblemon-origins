"""Exact OFF geometry witness and read-only snapshot preflight for two proposed Guardian seats."""
from argparse import ArgumentParser
from collections import deque
from functools import lru_cache
from hashlib import sha256
import json
from math import dist, floor
from pathlib import Path
from zipfile import ZipFile

from iceglass_campaign_plan import build as iceglass_walk, exact, HOSTED, REGION
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk as decode

HERE=Path(__file__).resolve().parent
WORLD='ORIGINS-Private-Rehearsal'
AIR='minecraft:air'
WHITE_SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
WHITE_PROOF='53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c'
WHITE_ROUTE='f8a3bea6ca043c7b1b97e44b10569c29c5e0d8a9ae855e1fab61da587d6f58e0'
ICE_PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'
PROPOSALS={
 'whiteout': dict(name='Whiteout Roost', chamber='Crown Perch',tier=10,
   guardian=(-611,162,-2253),observe=(-606,162,-2256),loot=(-599,162,-2249),egg=(-596,162,-2253)),
 'iceglass': dict(name='Iceglass Relay',chamber='High Relay',tier=6,
   guardian=(-1437,125,-1874),observe=(-1431,125,-1874),loot=(-1424,125,-1873),egg=None),
}
SEAT_SHA={
 'whiteout':'2051b551996baf0ee87fa8fa7c26d954d881358adf935fe12f7a48a4e00db82d',
 'iceglass':'f76dc9935ac19bedb93bf3e623df817c372cd3d220773ab3a6287ceb944c1998',
}
FLOOR={f'minecraft:{n}' for n in ('andesite','tuff','cyan_terracotta','snow_block','polished_tuff','calcite','polished_andesite')}

def require(ok,label):
    if not ok: raise ValueError(label)

def canonical(doc):
    return (json.dumps(doc,sort_keys=True,indent=2)+'\n').encode()

def pin(path,d):
    require(path.is_file() and not path.is_symlink(),'exact ordinary input needed')
    return exact(path.read_bytes(),d)

def sha(b): return sha256(b).hexdigest()

def state(path):
    with ZipFile(path) as z:
        m=json.loads(z.read('World-Region-SHA256.json'))['regions']
        p=json.loads(z.read('Trial-Verification.json'))['pack_sha256']
        require(len(m)==42 and len(p)==18,'wrong canonical runtime fixture')
        for name,want in p.items():
            exact(z.read(WORLD+'/datapacks/'+name),want)
        return m,p,sha(z.read(WORLD+'/level.dat'))

def roost(path):
    text=pin(HERE/'whiteout_roost_walk.mjs',WHITE_ROUTE).decode()
    knots=list(map(tuple,json.loads('['+text.split('const FEET=[',1)[1].split('];',1)[0].strip().removesuffix(',')+']')))
    dense=[]
    for a,b in zip(knots,knots[1:]):
        n=abs(b[0]-a[0])+abs(b[2]-a[2])
        require(n>0 and (a[0]==b[0] or a[2]==b[2]) and (a[1]==b[1] or (n==1 and abs(a[1]-b[1])==1)),
                'invalid preserved Whiteout steering edge')
        dense.extend(tuple(a[k]+(b[k]-a[k])*i//n for k in range(3)) for i in range(n))
    dense.append(knots[-1])
    p=json.loads(pin(path,WHITE_PROOF))
    mid=tuple(p['rooms']['Crown Perch'])
    stop=tuple(p['return'])
    require(mid in dense and stop in dense and dense.index(mid)<dense.index(stop),'lost Crown Perch egress')
    return dense[:dense.index(mid)+1],dense[dense.index(mid):dense.index(stop)+2],tuple(p['entry'])

def read_blocks(archive,regions):
    @lru_cache(maxsize=6)
    def region(n):
        with ZipFile(archive) as z: return records(exact(z.read(WORLD+'/'+n),regions[n]))
    @lru_cache(maxsize=96)
    def chunk(cx,cz):
        n=f'region/r.{cx//32}.{cz//32}.mca'
        if n not in regions: return None
        packet=region(n).get(chunk_key(cx,cz))
        return decode(payload(packet),cx,cz) if packet else None
    def read(p):
        x,y,z=p; section=chunk(x//16,z//16)
        return None if section is None else section.get((x%16,y,z%16),AIR)
    return read

def is_dry(read,p,height=2):
    x,y,z=p
    return read((x,y-1,z)) in FLOOR and all(read((x,y+h,z))==AIR for h in range(height))

def flat_connector(read,origin,target,avoid):
    require(origin[1]==target[1],'local connector must stay level')
    q=deque([(origin,)]); seen={origin}
    while q:
        path=q.popleft(); x,y,z=path[-1]
        if path[-1]==target: return list(path)
        for a,c in ((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+a,y,z+c)
            if abs(n[0]-origin[0])+abs(n[2]-origin[2])<=14 and n not in seen and n not in avoid and is_dry(read,n):
                seen.add(n);q.append((*path,n))
    raise ValueError('no original dry level connector')

def clear_eye(read,observation,to):
    eye=(observation[0]+.5,observation[1]+1.62,observation[2]+.5)
    target=(to[0]+.5,to[1]+1.1,to[2]+.5)
    n=int(dist(eye,target)*64)+1
    cells={tuple(floor(a+(b-a)*i/n) for a,b in zip(eye,target)) for i in range(n+1)}
    require(all(read(p)==AIR for p in cells),'telegraph air is occupied/unknown')
    return sorted(cells)

def make_seat(name,archive,proof):
    d=PROPOSALS[name]
    source,proof_pin=(WHITE_SOURCE,WHITE_PROOF) if name=='whiteout' else (HOSTED,ICE_PROOF)
    pin(archive,source);pin(proof,proof_pin)
    regions,packs,level=state(archive)
    read=read_blocks(archive,regions)
    if name=='whiteout':
        out,back,mouth=roost(proof)
    else:
        p=iceglass_walk(archive,proof)
        out,back=[[tuple(v[:3]) for v in leg] for leg in p['path']]
        q=json.loads(proof.read_bytes())
        mouth=tuple(q['front_threshold'])
        back=back[:back.index(tuple(q['old_return_contact']))+1]
        require(regions['region/r.-3.-4.mca']==REGION,'wrong Iceglass terrain')
    g=d['guardian'];o=d['observe']; loot=d['loot'];egg=d['egg']; cross=out[-1]
    x,y,z=g
    envelope={(x+i,y,z+j) for i in range(-1,2) for j in range(-1,2)}
    require(len(set([g,o,loot,cross]+([egg] if egg else [])))==(5 if egg else 4),'reserved coordinates alias')
    require(dist(g,o)>=4 and dist(g,loot)>=8 and (egg is None or dist(g,egg)>=8 and dist(egg,loot)>=4),
            'guardian/observation/rewards insufficiently separated')
    require(not envelope & (set(out)|set(back)|{o,loot,egg}),'candidate body obstructs signed circulation')
    require(all(is_dry(read,p,3) for p in envelope|{o,loot}|({egg} if egg else set())),
            'unsafe/occupied/unloaded reserved guardian space')
    require(all(is_dry(read,p) for p in out+back),'signed circulation physically changed')
    for leg in (out,back):
        for a,b in zip(leg,leg[1:]):
            require(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1,'invalid native signed step')
            if a[1]!=b[1]:
                require(all(read((p[0],max(a[1],b[1])+1,p[2]))==AIR for p in (a,b)),'signed stair head blocked')
    require(mouth in out and not set(out[:-1])&set(back) and mouth not in back,
            'independent exit must not pass primary mouth or original entrance track')
    connector=flat_connector(read,cross,o,envelope)
    flat_connector(read,cross,g,set())
    rays=clear_eye(read,o,g)
    # Live reader probes only the room, not far historical chunks on the certified routes.
    require(not set(back+out)&({loot}|({egg} if egg else set())), 'reserved rewards obstruct original circulation')
    local=set(rays)
    for a,b,c in set(connector)|envelope|{loot}|({egg} if egg else set()):
        local.update((a,b+i,c) for i in range(-1,3 if (a,b,c) in envelope|{o,loot,egg} else 2))
    witnesses=local|{(a,b+i,c) for a,b,c in out+back for i in range(-1,2)}
    relevant={f'region/r.{a//512}.{c//512}.mca' for a,_,c in witnesses}
    return dict(schema='origins/private-articuno-guardian-seat/1',room=name,**d,status='proposed_geometry_only',
        activation=False,cobblemonLoaded=False,victory=False,terrainChanges=0,source=source,proof=proof_pin,
        levelSha256=level,packSha256=packs,regionSha256={n:regions[n] for n in sorted(relevant)},
        chamberContact=cross,approach=out,roomToObservation=connector,
        independentRetreat=[*reversed(connector),*back[1:]],originalReturn=back[-1],blockedPrimaryMouth=mouth,
        guardianEnvelope=sorted(envelope),telegraphAir=rays,
        localWitnesses=[[*p,read(p)] for p in sorted(local)],
        witnesses=[[*p,read(p)] for p in sorted(witnesses)])

def verify_loaded_seat(doc,room,tier,read,entity_count):
    """Caller must supply real already-loaded block data or None, and local body intersection count or None.
    Does not read chunks, force-load, move, spawn, give credit, or change realm/level by itself.
    """
    require(room in PROPOSALS and doc['room']==room and tier==doc['tier']==PROPOSALS[room]['tier'],
            'exact room and tier required')
    require(sha(canonical(doc))==SEAT_SHA[room],'exact signed seat receipt required')
    require(doc['activation'] is False and doc['status']=='proposed_geometry_only','OFF proposal only')
    require(all(read((x,y,z))==m for x,y,z,m in doc['localWitnesses']),'unsigned, wrong, occupied, or unloaded native block witness')
    occupied=entity_count(tuple(map(tuple,doc['guardianEnvelope'])))
    require(type(occupied) is int and occupied==0,'unknown or occupied guardian body envelope')
    return True

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument('room',choices=PROPOSALS)
    a.add_argument('archive',type=Path);a.add_argument('proof',type=Path);a.add_argument('output',type=Path)
    a.add_argument('--verify',action='store_true')
    a.add_argument('--snapshot',type=Path,help='strict local snapshot preflight, never a native gameplay receipt')
    x=a.parse_args()
    expected=canonical(make_seat(x.room,x.archive,x.proof))
    require(sha(expected)==SEAT_SHA[x.room],'regenerated seat hash disagrees with reviewed pin')
    if x.verify:
        require(x.output.read_bytes()==expected,'existing seat receipt not exact')
    if x.snapshot:
        require(x.verify,'snapshot requires verifying a retained exact seat receipt')
        snap=json.loads(x.snapshot.read_bytes())
        require(set(snap)=={'room','tier','blocks','occupiedEntities'} and snap['room']==x.room,'wrong read-only snapshot scope')
        blocks={(a,b,c):m for a,b,c,m in snap['blocks']}
        require(len(blocks)==len(snap['blocks']),'ambiguous repeated snapshot block')
        verify_loaded_seat(json.loads(expected),x.room,snap['tier'],blocks.get,lambda _ :snap['occupiedEntities'])
        print('Read-only supplied room snapshot consistent; no game server or native authority verified.')
    if not x.verify:
        with x.output.open('xb') as f: f.write(expected)
    print(sha(expected))

if __name__=='__main__': main()
