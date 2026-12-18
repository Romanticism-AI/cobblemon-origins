"""Stage a single exact Splitreed derivative of the reviewed six-region save."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_private_reviewed_six import decode, records
from galespine_lee_spall import payload
from offline_anvil import parse_chunk
from prepare import prepare, WORLD

SOURCE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
OVERLAY='275706f612aeaf04b0a8506fb156722c606f6c76dcc0ee56d341dba43aa4c6df'
BASE_REGION='e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd'
NEW_REGION='88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6'
PROOF='f062ab9f7f89d833f1578bf440107955f55364fc456821419d0fbb61c3d2dfb6'
REGION='region/r.1.1.mca'
MARK='Splitreed-Native-Walk.json'
ROAD=(919,69,615)
SADDLE=(924,71,703)
WEST=(883,74,628)
EAST=(976,76,652)

def sha(data):return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)

def area(raw,plant):
    out={}
    for i,p in records(raw).items():
        cx,cz=32+i%32,32+i//32
        if not 51<=cx<=65 or not 36<=cz<=46:continue
        cells=parse_chunk(payload(p),cx,cz,persistent_spruce=True) if plant else decode(p,cx,cz,REGION)
        out.update({(16*cx+x,y,16*cz+z):m.removeprefix('minecraft:') for (x,y,z),m in cells.items()})
    return out

def route(old,start,end):
    q=deque([start]);prev={start:None}
    while q:
        x,y,z=p=q.popleft()
        if p==end:break
        for a,b in ((x,z-1),(x-1,z),(x+1,z),(x,z+1)):
            for h in (y,y+1,y-1):
                v=a,h,b
                if v not in prev and old.get((a,h-1,b)) in {'tuff','polished_tuff','basalt','andesite','polished_andesite','clay','stone','blackstone','smooth_basalt'} and all(
                    (u,max(y,h)+i,w) not in old for u,w in ((a,b),(x,z)) for i in (0,1,2)):
                    prev[v]=p;q.append(v)
    need(end in prev,'old freight shoulder is not dry/connected')
    p=end;out=[]
    while p is not None:
        out.append(p);p=prev[p]
    return out[::-1]

def plan(archive,overlay):
    need(sha(archive.read_bytes())==SOURCE and sha(overlay.read_bytes())==OVERLAY,'unreviewed inputs')
    with ZipFile(archive) as a, ZipFile(overlay) as b:
        need(set(b.namelist())=={REGION,'Splitreed-Backwater-Proof.json'},'unexpected terrain contents')
        prior=a.read(WORLD+'/'+REGION); new=b.read(REGION)
        proof=b.read('Splitreed-Backwater-Proof.json')
        need((sha(prior),sha(new),sha(proof))==(BASE_REGION,NEW_REGION,PROOF),'region or proof drift')
    old=area(prior,False); terrain=area(new,True)
    p=json.loads(proof)
    branches=[[tuple(q) for q in v['foot_profile']] for v in p['native_feet_stats']]
    west,east=branches
    need([len(west),len(east)]==[121,104] and west[0]==WEST and east[0]==EAST and
         west[-1]==east[-1]==SADDLE and set(west)&set(east)=={SADDLE},'not both signed return lines')
    first=route(old,ROAD,WEST); last=route(old,EAST,ROAD)
    concat=(first+west[1:],list(reversed(east))+last[1:])
    def pack(path):
        result=[]
        for x,y,z in path:
            p=x,y-1,z
            south=(x,y,z)
            need(p in terrain and all((x,y+i,z) not in terrain for i in (0,1,2)),'invalid dry tread '+str(south))
            result.append((*south,terrain[p]))
        return result
    return new,dict(oldWestMoves=len(first)-1,oldEastMoves=len(last)-1,
                    rows=[pack(a) for a in concat],checkpoints=[WEST,SADDLE,EAST],
                    sourceRegion=BASE_REGION,candidateRegion=NEW_REGION,stageProof=PROOF)

def stage(archive,overlay,server_jar,output):
    raw,data=plan(archive,overlay)
    prepare(archive,output,server_jar)
    target=output/WORLD/REGION
    need(sha(target.read_bytes())==BASE_REGION,'post-prepare source drift')
    target.write_bytes(raw)
    with (output/MARK).open('xb') as out:
        out.write((json.dumps(data,separators=(',',':'))+'\n').encode())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','overlay','server-jar','output'):p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
