"""Exact native geometry survey of four candidate habitats, no spawns or labels."""
from argparse import ArgumentParser
from collections import Counter,deque
from hashlib import sha256
from math import floor,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from windfold_tread_review import load
WORLD='6b8bf520bcbcfc4f00de21cf991384bf358f2f73eb9f3398bc35fb046edc7661'
ROSTER='8d4d00392705b6c5ec36a744bd6d5d3a67281cdde978bec44a9c4141ec31befe'
# Beds selected from the real authored landform, only later-region rows.
# Expected dry approach points broadly toward signed campaign road.
SITES=(
 ('F076','Moltres','Larvitar',7,'defensive',(-147,154,1936),(1,1),(-184,1900,-110,1975),{'basalt','tuff','deepslate','blackstone','smooth_basalt'},'Exposed mineral scree'),
 ('F072','Moltres','Gible',8,'aggressive',(-202,133,1929),(1,1),(-240,1890,-164,1967),{'terracotta','tuff','andesite'},'Dry eroded gully; burrow construction still absent'),
 ('F048','Zapdos','Mareep',7,'passive',(1943,142,-1301),(0,1),(1905,-1340,1981,-1263),{'moss_block','andesite'},'Existing moss grazing bench'),
 ('F039','Zapdos','Croagunk',7,'aggressive',(1965,149,-1200),(0,1),(1925,-1240,2005,-1160),{'clay','andesite','moss_block'},'Clay margin; wetness/cover treatment and live siting still held'),
)
PASS={'minecraft:air','minecraft:fern','minecraft:short_grass',None}
SOLID={'minecraft:'+m for m in ('andesite','basalt','blackstone','clay','deepslate','granite','moss_block','smooth_basalt','stone','terracotta','tuff')}
ADJ=((1,0),(-1,0),(0,1),(0,-1))
def sha(raw):return sha256(raw).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
def clear(w,p):return w.get(p) in PASS
def stand(w,p):
    x,y,z=p
    return w.get((x,y-1,z)) in SOLID and clear(w,p) and clear(w,(x,y+1,z)) and clear(w,(x,y+2,z))
def adjacent(w,p):
    x,y,z=p
    for dx,dz in ADJ:
        for dy in (0,1,-1):
            q=x+dx,y+dy,z+dz
            if not stand(w,q):continue
            if dy>0 and not clear(w,(x,y+3,z)):continue
            if dy<0 and not clear(w,(q[0],y+2,q[2])):continue
            yield q
def graph(w,origin,limit):
    seen={origin:None};step={origin:0};q=deque([origin])
    while q:
        p=q.popleft()
        if step[p]>=limit:continue
        for n in adjacent(w,p):
            if n not in seen:
                seen[n]=p;step[n]=step[p]+1;q.append(n)
    return seen,step
def path(seen,end):
    out=[end]
    while seen[out[-1]] is not None:out.append(seen[out[-1]])
    return out[::-1]
def visible(w,a,b):
    # Exact grid traversal from the player eye to a point inside the
    # candidate specimen body; no thin intermediate cell is skipped.
    start=(a[0]+.5,a[1]+1.62,a[2]+.5);end=(b[0]+.5,b[1]+.8,b[2]+.5)
    cell=[floor(n) for n in start];target=tuple(floor(n) for n in end)
    delta=[v-u for u,v in zip(start,end)]
    sign=[1 if t>0 else -1 if t<0 else 0 for t in delta]
    face=[((c+(d>0))-o)/t if d else float('inf') for c,d,o,t in zip(cell,sign,start,delta)]
    quantum=[abs(1/t) if t else float('inf') for t in delta]
    while True:
        if not clear(w,tuple(cell)):return False
        if tuple(cell)==target:return True
        nxt=min(face)
        if nxt>1:return False
        for k,t in enumerate(face):
            if abs(t-nxt)<1e-9:cell[k]+=sign[k];face[k]+=quantum[k]

def survey(w,site):
    family,realm,species,level,temper,bed,direction,box,materials,niche=site
    x,y,z=bed
    supports=Counter()
    for dx in (-1,0,1):
        for dz in (-1,0,1):
            q=(x+dx,y,z+dz);require(stand(w,q),'Missing exact flat clear 3×3 bed')
            supports[w[(q[0],y-1,q[2])].removeprefix('minecraft:')]+=1
    require(set(supports)<=materials,'Ecological floor does not match named candidate')
    local,steps=graph(w,bed,10)
    require(len(local)>=45,'Insufficient local dry standing area')
    dx,dz=direction
    choices=[]
    for p,s in steps.items():
        d=dist(p,bed)
        if not 4<=d<=5.5 or not visible(w,p,bed):continue
        dot=(p[0]-x)*dx+(p[2]-z)*dz
        if dot<2:continue
        choices.append((-dot,abs(d-4.8),s,p))
    require(choices,'No distinct visible close approach')
    approach=min(choices)[-1]
    seen,steps=graph(w,approach,28)
    options=[]
    for p,s in steps.items():
        d=dist(p,bed);dot=(p[0]-approach[0])*dx+(p[2]-approach[2])*dz
        if s<12 or d<13 or dot<5:continue
        options.append((int(visible(w,p,bed)),s,-dot,p))
    require(options,'No independent dry retreat')
    retreat=min(options)[-1];route=path(seen,retreat)
    require(all(stand(w,p) for p in route),'Retreat ceased to be dry')
    return {'family':family,'species':species,'realm':realm,'level':level,'temperament':temper,
        'bed':list(bed),'bedFloor':dict(supports),'localReachableStancesWithin10':len(local),
        'firstVisibleApproach':list(approach),'approachDistance':round(dist(approach,bed),3),
        'retreat':list(retreat),'retreatSteps':len(route)-1,'retreatDistanceFromBed':round(dist(retreat,bed),3),
        'retreatLineOfSightBroken':not visible(w,retreat,bed),'retreatFeet':route,'niche':niche,
        'geometryOnly':True,'actualSpawnApproved':False,'nativeClient':False}

def build(terrain,roster):
    require(sha(terrain.read_bytes())==WORLD,'Exact current native terrain only')
    raw=roster.read_bytes();require(sha(raw)==ROSTER,'Exact pinned proposal backlog only')
    rows=json.loads(raw)['cohorts'];results=[]
    with ZipFile(terrain) as z:
        for site in SITES:
            f,r,s,l,t,*_=site
            row=next(x for x in rows if x['family']==f and x['realm']==r)
            require((row['species'],row['level'],row['temperament'])==('cobblemon:'+s.lower(),l,t) and not row['actualSpawnApproved'],'Unreviewed ecological assignment')
            _,worlds=load((z,),site[7]);results.append(survey(worlds[z],site))
    return {'geometry':WORLD,'proposals':ROSTER,'sitedCandidates':results,'mapChanged':False,'nativeSpawnEnabled':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('terrain',type=Path);p.add_argument('roster',type=Path);a=p.parse_args()
    print(json.dumps(build(a.terrain,a.roster),indent=2,sort_keys=True))
