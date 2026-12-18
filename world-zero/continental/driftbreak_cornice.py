"""Optional north-cirque approach: avalanche shadow and independent upper cornice."""
import argparse
from collections import Counter,deque
from itertools import combinations
from gzip import decompress
import json
from math import exp,floor,hypot,inf
from pathlib import Path
from zipfile import ZipFile

from galespine_lee_spall import records,payload
from galespine_lee_spall import walk
from offline_anvil import SECTOR,parse_chunk
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from sparse_world import parse_masks

TWELVE='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
REGION='region/r.-3.-5.mca'
SOURCE='b35bd481838f26dc498847315592d835d0ab541e1a0a8488278bfdd1eac1eae4'
W=(-1205,169,-2493)
E=(-1115,170,-2501)
OLD_W=(-1194,156,-2488)
OLD_E=(-1109,157,-2485)
A=(-1205,171,-2516)
B=(-1115,170,-2518)
LEADS=((W,(-1205,169,-2508),A),(E,(-1115,170,-2510),B))
LOW=(A,(-1190,164,-2525),(-1174,160,-2529),(-1157,162,-2520),
     (-1138,166,-2520),B)
RIM=(A,(-1212,175,-2527),(-1205,183,-2543),(-1188,187,-2549),
     (-1168,185,-2550),(-1149,183,-2546),(-1124,177,-2534),B)
BANDS=((-2558,-1199,-1158),(-2554,-1206,-1140),(-2544,-1215,-1127),
       (-2535,-1218,-1116),(-2525,-1212,-1106),(-2518,-1208,-1107),
       (-2513,-1204,-1113))
ERRATICS=((-1202,-2552,4),(-1192,-2552,3),(-1176,-2540,5),(-1175,-2538,3),
          (-1161,-2555,4),(-1133,-2544,4),(-1118,-2529,3),(-1141,-2529,2))
LOW_OBS=(-1174,160,-2529)
RIM_OBS=(-1205,183,-2542)
VIEWS=(('driftcut',(-1166,161,-2525),(-1174.5,164.5,-2532.5)),('cornice',RIM_OBS,(-1178.5,161,-2524.5)))
ADJ=((1,0),(-1,0),(0,1),(0,-1))


def read(raw,regions=(-3,-5)):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=regions[0]*32+i%32,regions[1]*32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'}).items():
            cells[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return packets,cells

def first_hit(blocks,eye,aim):
    """Traverse exact voxel faces in order instead of sampling across thin corners."""
    delta=[b-a for a,b in zip(eye,aim)]
    cell=[floor(q) for q in eye]
    signs=[(d>0)-(d<0) for d in delta]
    interval=[abs(1/d) if d else inf for d in delta]
    times=[((q+(sign>0))-a)/d if sign else inf for q,a,d,sign in zip(cell,eye,delta,signs)]
    while True:
        key=tuple(cell)
        if key in blocks:return key
        t=min(times)
        if t>1:return None
        for i,v in enumerate(times):
            if abs(v-t)<1e-12:
                cell[i]+=signs[i]
                times[i]+=interval[i]


def footprint():
    return {(x,z) for (a,l,r),(b,k,s) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
        for x in range(round(l+(k-l)*(z-a)/(b-a)),round(r+(s-r)*(z-a)/(b-a))+1)}


def sculpt(old,mask):
    occupied={p[::2] for p in old}
    routes=[line(q) for q in (*LEADS,LOW,RIM)]
    low,high=[{p[::2] for p in q[5:-5]} for q in routes[2:]]
    req(not low&high,'Independent low and high interiors intersect')
    tread={}
    for leg in routes:
        for x,y,z in leg:req(tread.setdefault((x,z),y)==y,'Two conflicting treads at one column')
    for p in (E,W):tread.pop(p[::2])
    # Southern scallop keeps the old road and the terrain's colluvial toe apart.
    core={p for p in footprint() if p[1]<=-2525+abs(p[0]+1155)*.31}
    req(not (core|tread.keys())&occupied,f'New top overlaps older footprint {sorted((core|tread.keys())&occupied)[:12]}')
    def contact(q):return min(hypot(q[0]-x,q[1]-z) for x,_,z in (E,W))<3.5
    def near(q):return any((q[0]+a,q[1]+b) in occupied for a,b in ADJ)
    field=core|tread.keys()
    field|={(x+a,z+b) for x,z in tread.keys()-core for a,b in ADJ if (x+a,z+b) not in occupied and
             not near((x+a,z+b))}
    touches={p for p in field if near(p)}
    req(3000<=len(field)<=6000 and all((x//512,z//512)==(-3,-5) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in field),
        'Fractured reserve exceeds the assigned Whiteout Cirque boundary')
    req(touches and all(contact(p) for p in touches),f'Unexpected old-world connection {sorted(p for p in touches if not contact(p))[:10]}')
    grade={}
    for (x,z),y in tread.items():
        for a in range(-8,9):
            for b in range(-8,9):
                p=x+a,z+b;d=hypot(a,b)
                if d<=8 and p in field:grade[p]=min((d,y),grade.get(p,(99,0)))
    added={};tops={}
    for x,z in sorted(field):
        spine=-2549+6*exp(-((x+1140)/21)**2)
        horn=16*exp(-((z-spine)/11)**2)*exp(-((x+1178)/37)**2)
        gully=10*exp(-((z+2526-.08*(x+1168))/7)**2-((x+1174)/21)**2)
        toe=5*exp(-((x+1119)/19)**2-((z+2532)/12)**2)
        terrain=172+horn-gully+toe
        d,h=grade.get((x,z),(99,0)); blend=max(0,1-d/8)
        top=tread.get((x,z),round(terrain*(1-blend)+h*blend))-1
        tops[x,z]=top
        if (x,z) in tread:mat='tuff' if (x,z) in low else 'stone'
        elif horn>7 and z<=spine:mat='snow_block' if z<spine-2 else 'calcite'
        elif gully>7.4 and d>2.5:mat='packed_ice' if (z+2525)>.08*(x+1170) else 'tuff'
        elif toe>3:mat='andesite'
        else:mat='stone' if z<spine+7 else 'tuff'
        for v in range(min(149,top-7),top):
            bed=v-156+.11*(x+1170)+.20*(z+2538)
            added[x,v,z]=('calcite' if 7.5<bed<9.0 and z<-2525 else
                          'andesite' if 4<bed<6 else
                          'tuff' if v>=top-2 else 'stone')
        added[x,top,z]=mat
    for x,z,height in ERRATICS:
        for a,b,k in ((0,0,height),(1,0,height-1),(0,1,height-2),(-1,1,height-1)):
            q=x+a,z+b
            if k>0 and q in core and grade.get(q,(99,0))[0]>2.3:
                for j in range(1,k+1):
                    added[q[0],tops[q]+j,q[1]]='calcite' if j==k and b==0 else 'stone'
    req(all(all((x,v,z) in added for v in range(min(149,t-7),t+1)) for (x,z),t in tops.items()),
        'Anvil drift-cut foundation incomplete')
    # A local masonry snow-deflector keys into the uphill cut. Its leeward
    # work slab is reachable from the low route under the surviving edge of
    # the cap, but there is no door, ladder, or gate to block the main course.
    alcove={(x,z) for x in range(-1176,-1170) for z in range(-2532,-2529)}
    req(alcove<=core and not alcove&tread.keys(),'Drift refuge overlaps a signed route')
    for x,z in sorted(alcove):
        back=z==-2532
        pier=x==-1176
        bench=(-1175<=x<=-1174 and z==-2531)
        for y in range(160,175):added.pop((x,y,z),None)
        tops[x,z]=159
        added[x,159,z]='polished_tuff'
        if back:
            # The wall dies into a stair-stepped shoulder, leaving the east
            # side open and keeping the exact old visual witness in place.
            stop={-1176:166,-1175:166,-1174:166,-1173:165,-1172:163,-1171:161}[x]
            for y in range(160,stop):
                added[x,y,z]='stone_bricks' if y!=163 or x<-1173 else 'tuff_bricks'
        elif pier:
            for y in range(160,165 if z==-2531 else 163):
                added[x,y,z]='stone_bricks' if y<162 else 'tuff_bricks'
        elif bench:
            added[x,160,z]='polished_tuff'
    for z,y,l,r in ((-2532,165,-1176,-1174),(-2531,165,-1176,-1173),(-2530,164,-1176,-1175)):
        for x in range(l,r+1):
            added[x,y,z]='tuff_bricks'
            if z==-2532:added[x,y+1,z]='snow_block'
    # Three overlapping diagonal lobes, all separated from signed feet,
    # read as one deposit/fault than as identical long stair treads.
    tongues=((-1197,-2537,1),(-1196,-2537,1),(-1196,-2536,2),(-1195,-2536,2),
             (-1195,-2535,2),(-1194,-2535,2),(-1194,-2534,1),(-1193,-2534,2),
             (-1193,-2533,1),(-1192,-2533,2),(-1192,-2532,1),(-1191,-2532,1),
             (-1191,-2531,1),(-1190,-2531,1))
    for i,(x,z,h) in enumerate(tongues):
        q=x,z
        req(q in core and grade.get(q,(99,0))[0]>=4.5,'Colluvium must stay off all signed route shoulders')
        for j in range(1,h+1):
            added[x,tops[q]+j,z]=('calcite' if j==h and i<11 else
                                 'snow_block' if j==h else 'andesite')
        tops[q]+=h
    joined=old|added
    for leg in routes:
        req(all((x,y-1,z) in joined and all((x,y+n,z) not in joined for n in range(3)) for x,y,z in leg)
            and all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                  all((u,min(y,b)+2,v) not in joined for u,v in ((x,z),(a,c)))
                  for (x,y,z),(a,b,c) in zip(leg,leg[1:])), 'Signed footing or ordinary jump unavailable')
    retreat=(-1174,160,-2530)
    open_side=(-1171,160,-2530)
    req(all((open_side[0],open_side[1]+i,open_side[2]) not in joined for i in range(5)) and
        len(walk(joined,retreat,open_side))==4,'Open side shall remain a three-step dry line of retreat')
    req(len(walk(joined,LOW_OBS,retreat))==2 and len(walk(joined,retreat,LOW_OBS))==2
        and all((retreat[0],retreat[1]+i,retreat[2]) not in joined for i in (0,1,2)),
        'Actual lee refuge must remain a simple dry side step and retreat')
    original=[walk(old,a,b) for a,b in ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))]
    req([len(q)-1 for q in original[:2]]==[48,46],'Exact Whiteout Cirque road tie differs')
    req([len(r) for r in original]==[len(walk(joined,a,b)) for a,b in
        ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))],'Original road distance changed')
    req(all((x,y-1,z) in joined and all((x,y+i,z) not in joined for i in (0,1))
            for route in original for x,y,z in route),'Original signed feet obstructed')

    # Every surface connection into the old terrain is local to these toes.
    # Pairwise shortest-distance equality proves the new bay cannot shorten
    # any old path by entering at one old toe and returning via another.
    edges={(x+a,z+b) for x,z in touches for a,b in ADJ}&occupied
    old_feet=sorted((x,y+1,z) for x,y,z in old if (x,z) in edges and
                    (x,y+1,z) not in old and (x,y+2,z) not in old)
    for p,q in combinations(old_feet,2):
        req(len(walk(old,p,q))==len(walk(joined,p,q)),f'Existing dry walk cut short at {p}, {q}: {len(walk(old,p,q))-1} to {len(walk(joined,p,q))-1}')
    ready={A[::2]};q=deque(ready)
    while q:
        x,z=q.popleft()
        for a,b in ADJ:
            p=x+a,z+b
            if p not in tops or p in ready or abs(tops[p]-tops[x,z])>1:continue
            if any((u,min(tops[p],tops[x,z])+j,v) in joined for u,v in (p,(x,z)) for j in (2,3)):continue
            if any((p[0],tops[p]+j,p[1]) in joined for j in (1,2)):continue
            ready.add(p);q.append(p)
    req(len(ready)>=.80*len(field) and (low|high)<=ready,f'Empty slope or isolated signed section: {len(ready)}/{len(field)}')
    eyes={}
    for label,feet,aim in VIEWS:
        req(feet in routes[2] or feet in routes[3],f'No verified camera footing: {feet}')
        x,y,z=feet;eye=(x+.5,y+1.62,z+.5)
        target=first_hit(joined,eye,aim)
        req(target in added and target!=feet,'No local native camera subject '+label)
        eyes[label]={'feet':feet,'eyes':eye,'aim':aim,'solidFirstHit':target,'material':added[target]}
    return added,routes,original,field,ready,touches,eyes,old_feet


def build(host,masks,out):
    pinned(host.read_bytes(),TWELVE)
    mask=parse_masks(json.loads(decompress(pinned(masks.read_bytes(),MASK))))['articuno']
    with ZipFile(host) as z:previous=pinned(z.read(REGION),SOURCE)
    packets,old=read(previous)
    add,routes,old_paths,field,ready,ties,eyes,old_feet=sculpt(old,mask)
    raw,changes=write_packets(previous,packets,add)
    current,decoded=read(raw)
    changed={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(decoded==old|add and len(changed)==changes and
        raw[SECTOR:2*SECTOR]==previous[SECTOR:2*SECTOR] and
        all(current[k]==v for k,v in packets.items() if k not in changed),'Unsigned native bytes changed')
    report={'schema':'origins/private-driftbreak-cornice/1','name':'Driftbreak Cornice','realm':'Articuno',
            'source':TWELVE,'sourceRegion':SOURCE,'candidateRegion':digest(raw),'region':REGION,'newColumns':len(field),
            'newBlocks':len(add),'connectedDryColumns':len(ready),'unchangedOldPackets':sum(current[k]==v for k,v in packets.items()),
            'oldOccupiedColumnsChanged':0,'oldContacts':[W,E],'oldCampaignWitnesses':[OLD_W,OLD_E],
            'contactColumns':sorted(ties),'oldContactFeetWithConservedDistances':old_feet,'existingRoadSteps':[len(q)-1 for q in old_paths],
            'treads':routes,'trailEdges':[len(q)-1 for q in routes],
            'circuitEdges':[sum(len(routes[i])-1 for i in (0,1,n))+94 for n in (2,3)],
            'cameras':eyes,'dryRefugeWitness':(-1174,160,-2530),'openRefugeSideWitness':(-1171,160,-2530),'offTrailTongueColumns':14,'materials':dict(Counter(add.values())),
            'worldRuntimeOrNodesAdded':False,'nativePlayVerified':False,'deploy':False}
    out.mkdir()
    with ZipFile(out/'Driftbreak-Cornice-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Driftbreak-Cornice-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(out/'Driftbreak-Cornice-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(current),
            'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(current),'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Private terrain with no world metadata or runtime.')
    print(json.dumps({k:v for k,v in report.items() if k!='treads'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','masks','out'):p.add_argument(n,type=Path)
    a=p.parse_args();build(a.host,a.masks,a.out)
