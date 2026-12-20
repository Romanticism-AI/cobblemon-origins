"""Recompute full three-realm dry route graph for the exact combined landscape review."""
from argparse import ArgumentParser
from collections import deque
from functools import partial
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,re,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
COMBINED='3a8b68781b664a692d84ca1c79215b6b025c4d0cabb797362fd740283f6d21dd'
REGION=re.compile(r'region/r\.(-?\d+)\.(-?\d+)\.mca\Z')
CENTRAL=(-90,76,-101)
# Actual plants are passable, but are not legal supporting blocks.
PASSABLE={'minecraft:short_grass','minecraft:fern','minecraft:air'}
ADJ=((1,0),(-1,0),(0,1),(0,-1))
OFF=64

def load_bits(archive,expected):
    observed=sha256(archive.read_bytes()).hexdigest()
    if observed!=expected:raise ValueError('unreviewed landscape archive')
    blocks={}
    with ZipFile(archive) as container:
        for name in container.namelist():
            match=REGION.fullmatch(name)
            if not match:continue
            rx,rz=map(int,match.groups())
            for i,packet in records(container.read(name)).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                vox=parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
                for (x,y,z),m in vox.items():
                    if m in PASSABLE:continue
                    key=(cx*16+x,cz*16+z);blocks[key]=blocks.get(key,0)|(1<<(y+OFF))
    return blocks

def feet_masks(blocks):
    return {p:(m<<1)&~m&~(m>>1) for p,m in blocks.items()}

def distances(blocks,feet,start,targets):
    x,y,z=start
    if not feet.get((x,z),0)&(1<<(y+OFF)):raise ValueError('start is not supported')
    q=deque([start]);visited={(x,z):1<<(y+OFF)};found={start:0} if start in targets else {}
    remain=set(targets)-found.keys();total=1;step=0
    while q and remain:
        step+=1
        for _ in range(len(q)):
            x,y,z=p=q.popleft();bit=1<<(y+OFF)
            for dx,dz in ADJ:
                key=x+dx,z+dz
                candidates=feet.get(key,0)&(bit|(bit<<1)|(bit>>1))&~visited.get(key,0)
                if blocks[(x,z)]&(bit<<2):candidates&=~(bit<<1)
                if blocks.get(key,0)&(bit<<1):candidates&=~(bit>>1)
                if not candidates:continue
                visited[key]=visited.get(key,0)|candidates
                while candidates:
                    b=candidates&-candidates;candidates^=b
                    other=(key[0],b.bit_length()-1-OFF,key[1]);q.append(other);total+=1
                    if other in remain:found[other]=step;remain.remove(other)
    if remain:raise ValueError('unreachable verified waypoint '+str(sorted(remain)))
    return found,total

def report_for(archive,pin,old_proof):
    blocks=load_bits(archive,pin);feet=feet_masks(blocks)
    waypoints=old_proof['waypoints']
    homes={w['realm']:tuple(w['feet']) for w in waypoints if w['category']=='sanctuary'}
    targets={tuple(w['feet']) for w in waypoints}
    central,_=distances(blocks,feet,CENTRAL,targets)
    per_realm={}
    for realm,home in homes.items():
        site={tuple(w['feet']) for w in waypoints if w['realm']==realm}
        per_realm[realm],_=distances(blocks,feet,home,site)
    rows=[]
    for w in waypoints:
        coord=tuple(w['feet'])
        rows.append(dict(w,steps_from_archive=central[coord],steps_from_sanctuary=per_realm[w['realm']][coord]))
    progression={realm:{w['level']:w['steps_from_sanctuary'] for w in rows if w['realm']==realm and w['category']=='dungeon'} for realm in homes}
    if any(not levels[3]<levels[6]<levels[10] for levels in progression.values()):raise ValueError('changed route destroys milestone distance order')
    return rows,progression

def compare(base,combined,proof):
    data=json.loads(proof.read_text())
    if data['sha256']!=BASE:raise ValueError('incorrect baseline route reference')
    old,old_p=report_for(base,BASE,data)
    for native,prior in zip(old,data['waypoints'],strict=True):
        if any(native[k]!=prior[k] for k in ('steps_from_archive','steps_from_sanctuary')):
            raise ValueError('independent baseline disagreement '+native['name']+' '+str((native['steps_from_archive'],prior['steps_from_archive'],native['steps_from_sanctuary'],prior['steps_from_sanctuary'])))
    new,new_p=report_for(combined,COMBINED,data)
    return {'schema':'origins/landscape-combined-route-review/1','baseline':BASE,'candidate':COMBINED,
            'waypointsCompared':len(new),'oldProgression':old_p,'candidateProgression':new_p,
            'candidateHomeShortestFromArchive':{w['realm']:w['steps_from_archive'] for w in new if w['category']=='sanctuary'},
            'differences':[dict(name=b['name'],realm=b['realm'],old=a['steps_from_sanctuary'],new=b['steps_from_sanctuary'])
                           for a,b in zip(old,new,strict=True) if a['steps_from_sanctuary']!=b['steps_from_sanctuary']],
            'candidateWaypoints':new,'allSignedWaypointsReachable':True,'livePlayerTest':False,'completeCampaignRuntime':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','combined','proof','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(compare(a.base,a.combined,a.proof),f,indent=2);f.write('\n')
