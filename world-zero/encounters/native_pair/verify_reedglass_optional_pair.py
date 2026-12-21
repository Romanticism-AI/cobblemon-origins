"""Separate, unapproved Reedglass 2+2 geometry/roster draft; preserve canonical solo."""
from argparse import ArgumentParser
from collections import deque
from functools import lru_cache
from hashlib import sha256
import json
from math import dist,floor
from pathlib import Path
import sys
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT/'encounters')]
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index
MAP='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
REGION='6930c963086ad47162882595c6044fdb3554adc3dcb8a79b9d181f31481c0b3b'
PLACEMENTS='3dc5dec7db81588b530b69585263b779b3a7f8075cc039ec596a35d38f2fd5e7'
MILESTONES='c3e34b1998a240c10678b541c9b17ee4c5f73a14936c2f19f066ef10e20dc3ce'
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
JAR='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
GUARD=(1499,69,673);SUPPORT=(1502,69,668);FIRST=(1505,69,675);SECOND=(1505,69,671)
COMBINE=(1509,69,672);RETURN=(1503,69,681)
AIR='minecraft:air';FLOOR={'minecraft:stone_bricks','minecraft:polished_tuff','minecraft:cyan_terracotta'}
def sha(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def body(p):return {(p[0]+i,p[1],p[2]+j) for i in (-1,0,1) for j in (-1,0,1)}
def geometry(read):
    def dry(p):
        x,y,z=p;return read((x,y-1,z)) in FLOOR and all(read((x,y+i,z))==AIR for i in range(3))
    blocked=body(GUARD)|body(SUPPORT);feet=blocked|{FIRST,SECOND,COMBINE,RETURN}
    need(len(blocked)==18 and len(feet)==22 and all(dry(p) for p in feet),'obstructed/aliased exact dry seats')
    def route(start,end,excluded):
        q=deque([(start,)]);seen={start}
        while q:
            path=q.popleft();p=path[-1]
            if p==end:return path
            for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)):
                n=(p[0]+dx,p[1],p[2]+dz)
                if n not in seen and n not in excluded and dist(n,COMBINE)<=22 and dry(n):
                    seen.add(n);q.append((*path,n))
        raise ValueError('missing dry independent local route')
    routes={
      'firstCombine':route(FIRST,COMBINE,blocked),'secondCombine':route(SECOND,COMBINE,blocked),
      'firstReturn':route(FIRST,RETURN,blocked),'secondReturn':route(SECOND,RETURN,blocked),
      'soloCombineToGuardian':route(COMBINE,GUARD,body(SUPPORT)),
      'soloGuardianToReturn':route(GUARD,RETURN,body(SUPPORT)),
    }
    rays=[]
    for p in (FIRST,SECOND):
        for wild in (GUARD,SUPPORT):
            need(3<=dist(p,wild)<=16,'bad specimen distance')
            eye=(p[0]+.5,p[1]+1.62,p[2]+.5);target=(wild[0]+.5,wild[1]+1.1,wild[2]+.5)
            steps=int(dist(eye,target)*64)+1
            ray=sorted({tuple(floor(a+(b-a)*i/steps) for a,b in zip(eye,target)) for i in range(steps+1)})
            need(all(read(v)==AIR for v in ray),'occluded specimen ray');rays.append(ray)
    feet.update(p for path in routes.values() for p in path)
    w={}
    for x,y,z in feet:
        for i in (-1,0,1,2):w[(x,y+i,z)]=read((x,y+i,z))
    for ray in rays:
        for v in ray:w[v]=read(v)
    return dict(guardian=GUARD,support=SUPPORT,first=FIRST,second=SECOND,combine=COMBINE,returnAnchor=RETURN,
                routes=routes,rays=rays,witnesses=[[*p,v] for p,v in sorted(w.items())])
def proof(archive,catalog,jar):
    need(sha(archive.read_bytes())==MAP,'unexpected exact map; no implicit map transfer')
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'unexpected native data')
    pl=ROOT/'encounters/starter/placements.json';ms=ROOT/'encounters/milestones.json'
    need(sha(pl.read_bytes())==PLACEMENTS and sha(ms.read_bytes())==MILESTONES,'unexpected canonical room or milestone inputs')
    anchors=json.loads(pl.read_bytes())['rooms']['reedglass']['anchors']
    need(tuple(anchors['guardian'])==GUARD and tuple(anchors['combine'])==COMBINE and tuple(anchors['return'])==RETURN,'canonical contact anchors changed')
    canonical=next(x for x in json.loads(ms.read_bytes())['dungeons'] if x['id']=='reedglass')
    need(canonical['admission']['partyMinimum']==1 and canonical['activation'] is False and canonical['egg'] is False,'preserve canonical solo admission')
    with ZipFile(archive) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate map archive path')
        raw=z.read('region/r.2.1.mca')
    need(sha(raw)==REGION,'wrong exact Reedglass region');chunks=records(raw)
    @lru_cache(None)
    def chunk(cx,cz):
        p=chunks.get(chunk_key(cx,cz));return parse_chunk(payload(p),cx,cz) if p else None
    def read(p):
        x,y,z=p
        if (x//512,z//512)!=(2,1):return None
        c=chunk(x//16,z//16);return c.get((x%16,y,z%16),AIR) if c else None
    out=geometry(read)
    native=compile_loadouts(catalog,jar,ms)
    row=next(x for x in native['rows'] if x['dungeon']=='reedglass')
    need(row['nativeLevel']==5 and row['species']=='cobblemon:poliwag' and [m['id'] for m in row['moveOrder']]==['watergun'],'unexpected original guardian proposal')
    root=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F088')
    need(root['species']=='Poliwag' and 'Zapdos' in root['realms'],'wrong realm root')
    with ZipFile(jar) as z:data=json.loads(z.read(native_index(jar)['poliwag']))
    need('5:watergun' in data['moves'] or any(x.endswith(':watergun') and x.split(':')[0].isdigit() and int(x.split(':')[0])<=5 for x in data['moves']),'illegal native Water Gun')
    need('waterabsorb' in data['abilities'],'unexpected native ability')
    candidate=dict(root='F088',species='cobblemon:poliwag',nativeLevel=5,naturalMove='watergun',ability='waterabsorb')
    out.update(schema='origins/reedglass-optional-pair-geometry-draft/1',mapSha256=MAP,region='r.2.1.mca',regionSha256=REGION,
        placementsSha256=PLACEMENTS,milestonesSha256=MILESTONES,catalogSha256=CATALOG,cobblemonSha256=JAR,
        canonicalPartyMinimum=1,draftPartyMinimum=2,canonicalEgg=False,guardianSpecimen=candidate,supportSpecimen=candidate,
        distinctNativeUuidsRequired=True,mutableGeometry=False,activation=False,approval=False,actualNativeBattle=False,
        canonicalSoloUnchanged=True,visualApproval=False)
    return out
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();raw=json.dumps(proof(a.archive,a.catalog,a.jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
