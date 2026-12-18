"""Optional Articuno moraine recess, carved by wind and a receded melt pool."""
import argparse
from collections import Counter,deque
from itertools import combinations
from gzip import decompress
import json
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile

from galespine_lee_spall import records,payload
from galespine_lee_spall import first_hit,walk
from offline_anvil import SECTOR,parse_chunk
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from sparse_world import parse_masks

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
REGION='region/r.-3.-2.mca'
SOURCE='a30e67e6f2a0fbdfdd0eacfd3d59fdaab36e2801ce9148e6aa84cdbb9b507b26'
W=(-1501,87,-609)
E=(-1453,87,-603)
OLD_E=(-1464,93,-579)
OLD_W=(-1487,93,-587)
A=(-1500,88,-623)
B=(-1453,89,-620)
LEADS=((W,(-1501,87,-615),A),(E,(-1453,87,-611),B))
LOW=(A,(-1494,86,-636),(-1482,83,-643),(-1469,83,-637),B)
RIM=(A,(-1511,95,-636),(-1503,102,-654),(-1486,107,-664),
     (-1469,103,-655),(-1458,99,-642),(-1446,95,-630),B)
BANDS=((-677,-1492,-1476),(-672,-1507,-1466),(-664,-1516,-1458),
       (-649,-1525,-1448),(-635,-1521,-1437),(-624,-1511,-1435),(-616,-1496,-1446))
# Residual frost clusters run below the crest; only fractured stone faces the wind.
GROVES=((-1503,-631,6,1),(-1498,-638,8,1),(-1496,-645,7,2),(-1492,-650,5,2),
        (-1463,-631,7,-1),(-1460,-627,5,-1),(-1473,-646,6,1),(-1479,-650,7,1),
        (-1457,-635,5,-1),(-1444,-623,6,-1))
ERRATICS=((-1490,-657,4),(-1480,-658,3),(-1480,-647,3),(-1490,-633,2),
          (-1465,-629,2),(-1489,-672,5),(-1508,-648,4),(-1440,-632,4))
LOW_OBS=(-1482,83,-643)
RIM_OBS=(-1465,102,-650)
VIEWS=(('shadow-of-the-berm',LOW_OBS,(-1457.5,89,-637.5)),('windline',RIM_OBS,(-1499.5,97,-645.5)))
ADJ=((1,0),(-1,0),(0,1),(0,-1))


def read(raw):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=-96+i%32,-64+i//32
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
    # A thaw cut opens south of the bowl; the bottom is not a contiguous
    # southern shelf that short-circuits the old campaign.
    core={p for p in footprint() if p[1]<=-633+abs(p[0]+1475)*.42}
    req(not (core|tread.keys())&occupied,f'New top overlaps older footprint {sorted((core|tread.keys())&occupied)[:12]}')
    def contact(q):return min(hypot(q[0]-x,q[1]-z) for x,_,z in (E,W))<3.5
    def near(q):return any((q[0]+a,q[1]+b) in occupied for a,b in ADJ)
    field=core|tread.keys()
    field|={(x+a,z+b) for x,z in tread.keys()-core for a,b in ADJ if (x+a,z+b) not in occupied and
             (not near((x+a,z+b)) or contact((x+a,z+b)))}
    touches={p for p in field if near(p)}
    req(3000<=len(field)<=6000 and all((x//512,z//512)==(-3,-2) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in field),
        'Fractured reserve exceeds the assigned Moraine Shelf boundary')
    req(touches and all(contact(p) for p in touches),f'Unexpected old-world connection {sorted(p for p in touches if not contact(p))[:10]}')
    grade={}
    for (x,z),y in tread.items():
        for a in range(-8,9):
            for b in range(-8,9):
                p=x+a,z+b;d=hypot(a,b)
                if d<=8 and p in field:grade[p]=min((d,y),grade.get(p,(99,0)))
    added={};tops={}
    for x,z in sorted(field):
        axis=-1499+18*exp(-((z+667)/18)**2)
        moraine=22*exp(-((x-axis)/20)**2-((z+659)/16)**2)
        basin=11*exp(-((x+1480)/17)**2-((z+637)/10)**2)
        spur=8*exp(-((x+1446)/12)**2-((z+635)/13)**2)
        terrain=92+moraine+spur-basin
        d,h=grade.get((x,z),(99,0));blend=max(0,1-d/8)
        top=tread.get((x,z),round(terrain*(1-blend)+h*blend))-1
        tops[x,z]=top
        if (x,z) in tread:
            mat='tuff' if (x,z) in low else 'andesite'
        elif basin>5.8:
            mat='packed_ice' if basin>8.8 else 'tuff'
        elif moraine>8 and x<axis+5:
            mat='snow_block' if x<axis else 'calcite'
        elif spur>3 and x>-1452:
            mat='stone'
        else:
            lee=min(hypot(x-u,z-v) for u,v,_,_ in GROVES)
            mat=('moss_block' if lee<3.3 and z>-651 and d>3 else
                 'andesite' if z<-643 else 'tuff')
        for v in range(min(77,top-6),top):
            # Exposed debris bands dip through the bowl and end in rock, not a two-tone wall.
            layer=v-79+.14*(x+1490)+.08*(z+639)
            added[x,v,z]=('calcite' if 7.5<layer<8.8 and x<-1473 and z<-638 else
                          'andesite' if 3.8<layer<6.6 else
                          'tuff' if v>=top-2 else 'stone')
        added[x,top,z]=mat
    for x,z,height in ERRATICS:
        for a,b,k in ((0,0,height),(1,0,height-1),(-1,1,height-2),(0,1,height-1)):
            q=x+a,z+b
            if k>0 and q in core and grade.get(q,(99,0))[0]>2.3:
                for j in range(1,k+1):
                    added[q[0],tops[q]+j,q[1]]='calcite' if j==k and b==0 else 'stone'
    planted=[]
    for x,z,h,bend in GROVES:
        if (x,z) not in core or grade.get((x,z),(99,0))[0]<4:continue
        base=tops[x,z]
        for j in range(1,h+1):
            dx=bend if j>h//2 else 0
            added[x+dx,base+j,z]='spruce_log'
            if j==h//2+1:added[x,base+j,z]='spruce_log'
            if 2<j<h:
                for u,w in ((1,0),(0,1),(0,-1),(-1,0),(bend,1),(2*bend,0)):
                    q=x+dx+u,z+w
                    if q in core and grade.get(q,(99,0))[0]>2.4:
                        added.setdefault((q[0],base+j,q[1]),'spruce_leaves')
        added[x+bend,base+h+1,z]='spruce_leaves'
        planted.append([x,z,h])
    req(len(planted)>=6 and all(all((x,v,z) in added for v in range(min(77,t-6),t+1)) for (x,z),t in tops.items()),
        'Woodline too thin or shallow artificial underside')
    joined=old|added
    for leg in routes:
        req(all((x,y-1,z) in joined and all((x,y+n,z) not in joined for n in range(3)) for x,y,z in leg)
            and all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                  all((u,min(y,b)+2,v) not in joined for u,v in ((x,z),(a,c)))
                  for (x,y,z),(a,b,c) in zip(leg,leg[1:])), 'Signed footing or ordinary jump unavailable')
    original=[walk(old,a,b) for a,b in ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))]
    req([len(q)-1 for q in original[:2]]==[36,35],'Exact Moraine Shelf road tie differs')
    req(original==[walk(joined,a,b) for a,b in ((OLD_W,W),(OLD_E,E),(OLD_W,OLD_E))],'Original road retargeted')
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
    pinned(host.read_bytes(),TEN)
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
    report={'schema':'origins/private-winnow-hollow/1','name':'Winnow Hollow','realm':'Articuno',
            'source':TEN,'sourceRegion':SOURCE,'candidateRegion':digest(raw),'region':REGION,'newColumns':len(field),
            'newBlocks':len(add),'connectedDryColumns':len(ready),'unchangedOldPackets':sum(current[k]==v for k,v in packets.items()),
            'oldOccupiedColumnsChanged':0,'oldContacts':[W,E],'oldCampaignWitnesses':[OLD_W,OLD_E],
            'contactColumns':sorted(ties),'oldContactFeetWithConservedDistances':old_feet,'existingRoadSteps':[len(q)-1 for q in old_paths],
            'treads':routes,'trailEdges':[len(q)-1 for q in routes],
            'circuitEdges':[sum(len(routes[i])-1 for i in (0,1,n))+71 for n in (2,3)],
            'cameras':eyes,'materials':dict(Counter(add.values())),
            'worldRuntimeOrNodesAdded':False,'nativePlayVerified':False,'deploy':False}
    out.mkdir()
    with ZipFile(out/'Winnow-Hollow-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Winnow-Hollow-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(out/'Winnow-Hollow-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(current),
            'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(current),'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Private terrain with no world metadata or runtime.')
    print(json.dumps({k:v for k,v in report.items() if k!='treads'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','masks','out'):p.add_argument(n,type=Path)
    a=p.parse_args();build(a.host,a.masks,a.out)
