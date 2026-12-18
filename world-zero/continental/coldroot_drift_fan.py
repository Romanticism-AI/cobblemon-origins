"""Coldroot Drift Fan: a broad Articuno lee with a timber basin and exposed fracture benches."""
import argparse
from collections import Counter,deque
from itertools import combinations
from gzip import decompress
import json
from math import exp,hypot,sin
from pathlib import Path
from zipfile import ZipFile

from galespine_lee_spall import records,payload
from galespine_lee_spall import walk
from driftbreak_cornice import first_hit
from offline_anvil import SECTOR,parse_chunk
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from sparse_world import parse_masks

TWELVE='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
REGION='region/r.-3.-5.mca'
SOURCE='b35bd481838f26dc498847315592d835d0ab541e1a0a8488278bfdd1eac1eae4'
W=(-1486,125,-2141)
E=(-1501,116,-2105)
OLD_W=(-1491,136,-2156)
OLD_E=(-1507,133,-2121)
A=(-1469,125,-2141)
B=(-1471,120,-2105)
LEADS=((W,(-1479,125,-2141),A),(E,(-1488,120,-2105),B))
LOW=(A,(-1456,123,-2145),(-1436,121,-2147),(-1408,112,-2132),(-1395,112,-2114),
     (-1412,115,-2102),(-1433,118,-2093),(-1458,120,-2107),B)
RIM=(A,(-1466,135,-2167),(-1447,141,-2190),(-1410,143,-2197),(-1377,145,-2181),
     (-1355,139,-2149),(-1355,135,-2121),(-1380,126,-2091),(-1432,124,-2085),(-1471,121,-2093),B)
BANDS=((-2211,-1437,-1395),(-2205,-1458,-1380),(-2197,-1470,-1367),
       (-2182,-1476,-1354),(-2168,-1471,-1339),(-2153,-1469,-1330),
       (-2139,-1468,-1328),(-2128,-1470,-1335),(-2114,-1469,-1332),
       (-2105,-1473,-1335),(-2095,-1474,-1350),(-2083,-1458,-1363),
       (-2075,-1444,-1383),(-2070,-1427,-1401))
# Two groves occupy dry lee pockets either side of a central cobble wash.
# Those on the cold prow are fewer, shorter and bend low into the wind.
GROVES=((-1444,-2142,7,1),(-1441,-2137,9,1),(-1436,-2135,10,2),(-1433,-2131,12,1),
        (-1426,-2129,7,1),(-1423,-2123,9,1),(-1417,-2121,8,2),(-1413,-2117,10,1),
        (-1408,-2116,7,1),(-1404,-2114,8,1),(-1399,-2107,9,-1),
        (-1400,-2100,9,-1),(-1393,-2101,10,-1),(-1387,-2096,8,-1),
        (-1396,-2094,7,-1),(-1412,-2092,6,1),(-1420,-2098,8,1),
        (-1448,-2110,8,1),(-1452,-2106,7,1),(-1450,-2095,8,-1),
        (-1410,-2158,6,2),(-1403,-2164,7,2),(-1393,-2160,5,2),
        (-1375,-2133,6,1),(-1376,-2138,8,1),(-1372,-2128,5,1))
ERRATICS=((-1420,-2185,5),(-1418,-2185,4),(-1418,-2183,3),(-1415,-2181,2),
          (-1390,-2173,3),(-1388,-2168,4),(-1386,-2170,6),(-1382,-2164,2),
          (-1372,-2150,4),(-1368,-2147,3),(-1409,-2131,2),(-1406,-2133,4),
          (-1444,-2120,3),(-1440,-2117,2),(-1372,-2110,5))
VIEWS=(('outwash-woods',(-1395,112,-2114),(-1407.5,113.5,-2115.5)),
       ('fracture-bench',(-1377,145,-2181),(-1393.5,145.5,-2183.5)),
       ('fan-overlook',(-1377,145,-2181),(-1394.5,130,-2149.5)))
ADJ=((1,0),(-1,0),(0,1),(0,-1))


def read(raw,regions=(-3,-5)):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=regions[0]*32+i%32,regions[1]*32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'}).items():
            cells[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return packets,cells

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
    # Scallop the eroded northern and east sides rather than filling a
    # through-square. This cannot bring new columns into old contact.
    core={p for p in footprint() if not (p[0]>-1342 and -2143<p[1]<-2124 and
                                       p[0]>-1342+abs(p[1]+2134)*1.08)}
    req(not (core|tread.keys())&occupied,f'New top overlaps older footprint {sorted((core|tread.keys())&occupied)[:12]}')
    def contact(q):return min(hypot(q[0]-x,q[1]-z) for x,_,z in (E,W))<3.5
    def near(q):return any((q[0]+a,q[1]+b) in occupied for a,b in ADJ)
    field=core|tread.keys()
    field|={(x+a,z+b) for x,z in tread.keys()-core for a,b in ADJ if (x+a,z+b) not in occupied and
             not near((x+a,z+b))}
    touches={p for p in field if near(p)}
    req(11000<=len(field)<=18000 and all((x//512,z//512)==(-3,-5) and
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
        wx=-1417+11*sin((z+2164)/33)+7*exp(-((z+2103)/16)**2)
        # Dogleg outwash swale, two glacial lobe shoulders and a
        # split-rock prow. The dry swale is sheltered, not decorative liquid.
        wash=15*exp(-((x-wx)/21)**2-((z+2121)/28)**2)
        head=24*exp(-((x+1407)/44)**2-((z+2188)/29)**2)
        spur=20*exp(-((x+1351)/25)**2-((z+2148)/43)**2)
        rim=6*exp(-((x+1460)/15)**2-((z+2174)/26)**2)
        terrain=125+head+spur+rim-wash
        d,h=grade.get((x,z),(99,0));blend=max(0,1-d/8)
        top=tread.get((x,z),round(terrain*(1-blend)+h*blend))-1
        tops[x,z]=top
        shade= min(hypot(x-a,z-b) for a,b,_,_ in GROVES)
        split=abs(x+1399+.21*(z+2180))
        grain=1.6*sin(x*.28+z*.09)+1.1*sin(z*.23-x*.12)
        if head+spur>19 and split<4.6+grain:mat='calcite'
        elif head+spur>16.4+grain and (z<-2161 or x>-1364):mat='snow_block'
        elif wash>10 and abs(x-wx)<3.8+grain*.35 and d>2.8:mat='packed_ice'
        elif shade<4.7 and top<129:mat='moss_block'
        elif wash>5.3 or d<1.5 and top<131:mat='tuff'
        else:mat='andesite' if head+spur>15 else 'stone'
        for v in range(min(102,top-8),top):
            tilt=v-114+.15*(x+1440)+.10*(z+2156)
            added[x,v,z]=('calcite' if 14.5<tilt<17 and head+spur>9 and x>-1450 else
                          'andesite' if 9<tilt<12.5 else
                          'tuff' if v>=top-2 else 'stone')
        added[x,top,z]=mat
    # The exposed end of the mapped fracture is off the signed path.
    for x,z in ((-1394,-2184),(-1393,-2184),(-1394,-2183),(-1395,-2183)):
        req((x,z) not in tread and (x,z) in core,'Fracture tip conflicts with the upper tread')
        added[x,tops[x,z],z]='calcite'
    boulders=[]
    for x,z,height in ERRATICS:
        used=False
        for a,b,k in ((0,0,height),(1,0,height-1),(-1,1,height-2),(0,1,height-1)):
            q=x+a,z+b
            if k>0 and q in core and grade.get(q,(99,0))[0]>3:
                for j in range(1,k+1):
                    added[q[0],tops[q]+j,q[1]]='calcite' if j==k and b==0 else 'stone'
                used=True
        if used:boulders.append([x,z,height])
    planted=[]
    for x,z,height,bend in GROVES:
        if (x,z) not in core or grade.get((x,z),(99,0))[0]<4.2:continue
        base=tops[x,z]
        for j in range(1,height+1):
            dx=bend if j>height//2 else 0
            for a in range(min(0,dx),max(0,dx)+1):
                if j==height//2+1 or a==dx:added[x+a,base+j,z]='spruce_log'
            # Form two actual branch tiers and a taper rather than giving
            # every trunk the same full-height cuboid of leaves.
            crown0=max(3,round(height*.37));crown1=round(height*.64)
            if j<crown0:continue
            tier=j-crown0
            lower_rad=3 if height>=9 else 2
            radius=(lower_rad if tier in (0,1) else
                    (2 if j in (crown1,crown1+1) else 1))
            lean=1 if bend>0 else -1
            for u in range(-radius,radius+1):
                for w in range(-radius,radius+1):
                    if (u-.37*lean)**2+(w*1.22)**2 > (radius+.27)**2 or (
                        abs(u)+abs(w)>=radius+1 and (x+3*z+j+u*13+w*7)%5==0):continue
                    q=x+dx+u,z+w
                    if q in core and grade.get(q,(99,0))[0]>2.7:
                        added.setdefault((q[0],base+j,q[1]),'spruce_leaves')
        added[x+bend,base+height+1,z]='spruce_leaves'
        planted.append([x,z,height])
    req(len(planted)>=15 and len(boulders)>=7,'Insufficient physically siteable grove/fracture formations')
    req(all(all((x,v,z) in added for v in range(min(102,t-8),t+1)) for (x,z),t in tops.items()),
        'Empty foundation under new toe')
    joined=old|added
    for leg in routes:
        req(all((x,y-1,z) in joined and all((x,y+n,z) not in joined for n in range(3)) for x,y,z in leg)
            and all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                  all((u,min(y,b)+2,v) not in joined for u,v in ((x,z),(a,c)))
                  for (x,y,z),(a,b,c) in zip(leg,leg[1:])), 'Signed footing or ordinary jump unavailable')
    original=[walk(old,a,b) for a,b in ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))]
    req([len(q)-1 for q in original[:2]]==[22,86],'Exact Whiteout Cirque road tie differs')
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
    habitat={}
    for label,feet,palette in (('timber lee',VIEWS[0][1],{'tuff','moss_block','stone'}),
                              ('exposed stone',VIEWS[1][1],{'calcite','andesite','snow_block'})):
        x,y,z=feet
        standable=[(a,tops[a,b]+1,b) for a,b in sorted(ready) if 2<=hypot(a-x,b-z)<=16 and
             abs(tops[a,b]+1-y)<9 and added.get((a,tops[a,b],b)) in palette and
             all((a,tops[a,b]+d,b) not in joined for d in (1,2,3))]
        req(len(standable)>=350,'Proposed useful habitat is just a narrow corridor: '+label)
        habitat[label]={'approach':feet,'reachableCompatibleDryCellsInLocal16':len(standable),
                        'rangeFeetY':[min(h for a,h,b in standable),max(h for a,h,b in standable)],
                        'materials':dict(Counter(added[a,h-1,b] for a,h,b in standable)),
                        'huntSpawnRegistered':False,'professionResourceRegistered':False}
    req(eyes['outwash-woods']['material']=='spruce_log' and eyes['fracture-bench']['material']=='calcite',
        f'Native geographic differences are not visible from the signed routes: {eyes}')
    return added,routes,original,field,ready,touches,eyes,old_feet,planted,boulders,habitat


def build(host,masks,out):
    pinned(host.read_bytes(),TWELVE)
    mask=parse_masks(json.loads(decompress(pinned(masks.read_bytes(),MASK))))['articuno']
    with ZipFile(host) as z:previous=pinned(z.read(REGION),SOURCE)
    packets,old=read(previous)
    add,routes,old_paths,field,ready,ties,eyes,old_feet,planted,boulders,habitat=sculpt(old,mask)
    raw,changes=write_packets(previous,packets,add)
    current,decoded=read(raw)
    changed={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(decoded==old|add and len(changed)==changes and
        raw[SECTOR:2*SECTOR]==previous[SECTOR:2*SECTOR] and
        all(current[k]==v for k,v in packets.items() if k not in changed),'Unsigned native bytes changed')
    report={'schema':'origins/private-coldroot-drift-fan/1','name':'Coldroot Drift Fan','realm':'Articuno',
            'source':TWELVE,'sourceRegion':SOURCE,'candidateRegion':digest(raw),'region':REGION,'newColumns':len(field),
            'newBlocks':len(add),'connectedDryColumns':len(ready),'unchangedOldPackets':sum(current[k]==v for k,v in packets.items()),
            'oldOccupiedColumnsChanged':0,'oldContacts':[W,E],'oldCampaignWitnesses':[OLD_W,OLD_E],
            'contactColumns':sorted(ties),'oldContactFeetWithConservedDistances':old_feet,'existingRoadSteps':[len(q)-1 for q in old_paths],
            'treads':routes,'trailEdges':[len(q)-1 for q in routes],
            'circuitEdges':[sum(len(routes[i])-1 for i in (0,1,n))+108 for n in (2,3)],
            'cameras':eyes,'offScopeHabitatSiting':habitat,'nativeDriftApronTrees':planted,'erraticFormations':boulders,
            'footprintXZ':[min(x for x,z in field),min(z for x,z in field),max(x for x,z in field),max(z for x,z in field)],
            'maximumCrossSectionColumns':max(Counter(z for x,z in field).values()),'materials':dict(Counter(add.values())),
            'worldRuntimeOrNodesAdded':False,'nativePlayVerified':False,'deploy':False}
    out.mkdir()
    with ZipFile(out/'Coldroot-Drift-Fan-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Coldroot-Drift-Fan-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(out/'Coldroot-Drift-Fan-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(current),
            'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(current),'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Private terrain with no world metadata or runtime.')
    print(json.dumps({k:v for k,v in report.items() if k!='treads'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','masks','out'):p.add_argument(n,type=Path)
    a=p.parse_args();build(a.host,a.masks,a.out)
