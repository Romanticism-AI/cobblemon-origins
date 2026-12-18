"""Stage only exact 865e and its direct, reciprocal, signed Stormlee itinerary."""
import argparse
from collections import defaultdict,deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

QA=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(QA))
from build_private_reviewed_six import decode, records
from galespine_lee_spall import chunk_key
from stormlee_first_hunt import HOME, PROOF, verified, prove
from prepare import prepare, WORLD

SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
LENGTHS=[17,25,16,174,150,186,28,1]
MARKER='Stormlee-Signed-597-Native.json'
REGION_NAMES={'region/r.1.0.mca','region/r.1.1.mca'}
SIGN='ORIGINS-Field-Signs-OFF.zip'

def sha(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)

def floor_graph(dry):
    floors=defaultdict(list)
    for x,y,z in sorted(dry):
        if (x,y+1,z) not in dry and (x,y+2,z) not in dry:
            floors[x,z].append(y+1)
    def adjacent(p):
        x,y,z=p
        for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floors[a,b]:
                if abs(y-h)<=1 and (x,max(y,h)+1,z) not in dry and (a,max(y,h)+1,b) not in dry:
                    yield a,h,b
    return adjacent

def route(dry,start,goal,distances):
    neighbors=floor_graph(dry)
    legs=[]
    for (a,b),n in zip(zip(start,goal),distances,strict=True):
        parents={a:None};q=deque([a])
        while q:
            p=q.popleft()
            if p==b:break
            for nxt in neighbors(p):
                if nxt in parents:continue
                parents[nxt]=p;q.append(nxt)
        need(b in parents,'signed stop disconnected')
        p=b;out=[]
        while p is not None:
            out.append(p)
            p=parents[p]
        need(len(out)==n+1,'signed route distance changed')
        leg=list(reversed(out))
        need(all(v in set(neighbors(u)) and u in set(neighbors(v)) for u,v in zip(leg,leg[1:])),
             'signed route is not reversible')
        legs.append(leg)
    return legs

def read_exact(archive):
    need(archive.is_file() and not archive.is_symlink() and sha(archive.read_bytes())==SOURCE,
         'requires exact reviewed 865e archive')
    with ZipFile(archive) as z:
        members=z.namelist()
        region_hashes=json.loads(z.read('World-Region-SHA256.json'))['regions']
        need(len(region_hashes)==42 and all(sha(z.read(WORLD+'/'+n))==d for n,d in region_hashes.items()),
             'exact packaged region lineage differs')
        need({n.removeprefix(WORLD+'/') for n in members if n.startswith(WORLD+'/region/')}==set(region_hashes),
             'unexpected packaged regions')
        packs=json.loads(z.read('Trial-Verification.json'))['pack_sha256']
        need(len(packs)==18 and SIGN in packs and
             {n.split('/')[-1]:sha(z.read(n)) for n in members if n.startswith(WORLD+'/datapacks/')}==packs,
             'unexpected original runtime')
        level=sha(z.read(WORLD+'/level.dat'))
        doc=json.loads(z.read('Region-Preview-Verification.json'))
        signed=verified(doc)
        need([r['steps_from_previous'] for r in signed]==LENGTHS,'unsigned or shortened route')
        raw={n:records(z.read(WORLD+'/'+n)) for n in REGION_NAMES}
        dry={}
        for cx in range(40,61):
            for cz in range(16,41):
                name=f'region/r.{cx//32}.{cz//32}.mca'
                p=raw[name].get(chunk_key(cx,cz))
                if p:
                    for (u,y,v),m in decode(p,cx,cz,name).items():
                        x,j=16*cx+u,16*cz+v
                        if 644<=x<=966 and 265<=j<=650:dry[x,y,j]=m.removeprefix('minecraft:')
        need(prove(dry)==signed,'saved blocks do not match the published signed proof')
    stops=[tuple(r['feet']) for r in signed]
    legs=route(dry,[HOME,*stops[:-1]],stops,LENGTHS)
    flat=[p for leg in legs for p in leg[:-1]]+[stops[-1]]
    need(len(flat)==598,'missed exact 597 total edges')
    route_rows=[(x,y,z,dry[x,y-1,z]) for x,y,z in flat]
    return dict(schema='origins/private-stormlee-signed-597/1',source=SOURCE,routeProof=doc[PROOF],
        cells=route_rows,level=level,regions=region_hashes,packs={k:v for k,v in packs.items() if k!=SIGN},
        nativeWalkVerified=False,originalWayBack=True,operatorPlacement=False)

def stage(archive,server_jar,output):
    data=read_exact(archive)
    prepare(archive,output,server_jar)
    with (output/MARKER).open('xb') as f:
        f.write((json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','server-jar','output'):p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
