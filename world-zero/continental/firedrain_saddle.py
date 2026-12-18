"""Private low-level Ashford wilderness: two dry shoulders cut around a welded-ash bowl."""
import argparse
from collections import Counter,deque
from gzip import decompress
import json
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile

from emberwell_overflow import REGION,read
from galespine_lee_spall import first_hit,walk
from offline_anvil import SECTOR
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from sparse_world import parse_masks

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
SOURCE='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
E=(-935,107,590)
W=(-980,108,569)
OLD_E=(-935,101,598)
OLD_W=(-980,98,585)
A=(-937,108,570)
B=(-980,108,562)
LEADS=((E,(-935,108,580),A),(W,B))
LOW=(A,(-943,105,556),(-954,100,548),(-965,100,550),(-975,105,558),B)
RIM=(A,(-925,113,551),(-930,123,536),(-945,126,530),(-960,120,539),
     (-973,115,549),(-983,111,555),B)
BANDS=((525,-956,-938),(531,-974,-929),(539,-984,-919),(549,-988,-917),
       (559,-989,-917),(564,-982,-921),(566,-953,-922),(571,-945,-924),(578,-940,-927),(585,-937,-931))
# Sparse remnants of a glassy inward lip. All were set by hand and never
# cross either tread or fill the principal dry ash drainage.
RIBS=((-944,543,4),(-945,542,5),(-947,542,3),(-954,558,3),(-966,537,3),(-967,535,4),
      (-920,548,3),(-987,550,4),(-938,556,2),(-932,570,2))
LOW_OBS=(-954,100,548)
RIM_OBS=(-945,126,530)
VIEWS=(('welded-ash-lee',LOW_OBS,(-968.5,101.7,552.5),(-954,106,558),'blackstone'),
       ('fracture-rim',RIM_OBS,(-962.5,121.8,541.5),(-945,125,536),'calcite'))
ADJ=((1,0),(-1,0),(0,1),(0,-1))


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
    core=footprint()
    req(not (core|tread.keys())&occupied,f'New top overlaps older footprint {sorted((core|tread.keys())&occupied)[:12]}')
    def contact(q):return min(hypot(q[0]-x,q[1]-z) for x,_,z in (E,W))<3.5
    def near(q):return any((q[0]+a,q[1]+b) in occupied for a,b in ADJ)
    field=core|tread.keys()
    field|={(x+a,z+b) for x,z in tread.keys()-core for a,b in ADJ if (x+a,z+b) not in occupied and
             (not near((x+a,z+b)) or contact((x+a,z+b)))}
    touches={p for p in field if near(p)}
    req(2400<=len(field)<=6500 and all((x//512,z//512)==(-2,1) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in field),
        'Fractured reserve exceeds the assigned Ashford boundary')
    req(touches and all(contact(p) for p in touches),f'Unexpected old-world connection {sorted(p for p in touches if not contact(p))[:10]}')
    grade={}
    for (x,z),y in tread.items():
        for a in range(-8,9):
            for b in range(-8,9):
                p=x+a,z+b;d=hypot(a,b)
                if d<=8 and p in field:grade[p]=min((d,y),grade.get(p,(99,0)))
    added={};tops={}
    for x,z in sorted(field):
        ridgeAxis=-944-14*exp(-((z-528)/12)**2)+10*exp(-((z-545)/14)**2)
        ridge=17*exp(-((x-ridgeAxis)/21)**2-((z-537)/15)**2)
        washX=-957+10*exp(-((z-559)/16)**2)
        ash=11*exp(-((x-washX)/14)**2-((z-553)/11)**2)
        tuff=3*exp(-((x+975)/19)**2-((z-539)/12)**2)
        terrain=110+ridge-ash-tuff
        d,h=grade.get((x,z),(99,0)); blend=max(0,1-d/8)
        top=tread.get((x,z),round(terrain*(1-blend)+h*blend))-1
        tops[x,z]=top
        if (x,z) in tread:mat='tuff' if (x,z) in low else 'andesite'
        elif ash>5.6:mat='terracotta' if ash>7.5 else 'tuff'
        elif ridge>7 and abs(x-ridgeAxis)<4:mat='calcite'
        elif ridge>5 and x-ridgeAxis<-6:mat='basalt'
        elif tuff>1.8:mat='polished_tuff'
        else:mat='andesite'
        for v in range(min(94,top-5),top):added[x,v,z]='tuff' if v==top-1 else ('terracotta' if ash>5 else 'basalt')
        added[x,top,z]=mat
    for x,z,height in RIBS:
        for a,b,k in ((0,0,height),(1,0,height-1),(0,1,height-2)):
            q=x+a,z+b
            req(q in core and grade.get(q,(99,0))[0]>2.3,f'Fracture overlaps exact tread: {q}')
            for j in range(1,k+1):added[q[0],tops[q]+j,q[1]]='blackstone' if j==k else 'smooth_basalt'
    req(all(all((x,v,z) in added for v in range(min(94,t-5),t+1)) for (x,z),t in tops.items()),
        'Artificial shallow ledge underside')
    joined=old|added
    for leg in routes:
        req(all((x,y-1,z) in joined and all((x,y+n,z) not in joined for n in range(3)) for x,y,z in leg)
            and all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                  all((u,min(y,b)+2,v) not in joined for u,v in ((x,z),(a,c)))
                  for (x,y,z),(a,b,c) in zip(leg,leg[1:])), 'Signed footing or ordinary jump unavailable')
    original=[walk(old,a,b) for a,b in ((OLD_E,E),(OLD_W,W),(OLD_E,OLD_W))]
    req([len(q)-1 for q in original[:2]]==[12,18],'Exact Ashford road tie differs')
    req(original==[walk(joined,a,b) for a,b in ((OLD_E,E),(OLD_W,W),(OLD_E,OLD_W))],'Original road retargeted')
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
    for label,feet,aim,target,material in VIEWS:
        req(feet in routes[2] or feet in routes[3],f'No verified camera footing: {feet}')
        x,y,z=feet;eye=(x+.5,y+1.62,z+.5)
        req(added.get(target)==material and first_hit(joined,eye,tuple(v+.5 for v in target))==target,
            'Authored material first hit unavailable on exact standing eye: '+label)
        eyes[label]={'feet':feet,'eyes':eye,'aim':aim,'solidFirstHit':target,'material':material}
    return added,routes,original,field,ready,touches,eyes


def build(host,masks,out):
    pinned(host.read_bytes(),TEN)
    mask=parse_masks(json.loads(decompress(pinned(masks.read_bytes(),MASK))))['moltres']
    with ZipFile(host) as z:previous=pinned(z.read(REGION),SOURCE)
    packets,old=read(previous)
    add,routes,old_paths,field,ready,ties,eyes=sculpt(old,mask)
    raw,changes=write_packets(previous,packets,add)
    current,decoded=read(raw)
    changed={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(decoded==old|add and len(changed)==changes and
        raw[SECTOR:2*SECTOR]==previous[SECTOR:2*SECTOR] and
        all(current[k]==v for k,v in packets.items() if k not in changed),'Unsigned native bytes changed')
    report={'schema':'origins/private-firedrain-saddle/1','name':'Firedrain Saddle','realm':'Moltres',
            'source':TEN,'sourceRegion':SOURCE,'candidateRegion':digest(raw),'region':REGION,'newColumns':len(field),
            'newBlocks':len(add),'connectedDryColumns':len(ready),'unchangedOldPackets':sum(current[k]==v for k,v in packets.items()),
            'oldOccupiedColumnsChanged':0,'oldContacts':[E,W],'oldCampaignWitnesses':[OLD_E,OLD_W],
            'contactColumns':sorted(ties),'existingRoadSteps':[len(q)-1 for q in old_paths],
            'treads':routes,'trailEdges':[len(q)-1 for q in routes],
            'circuitEdges':[sum(len(routes[i])-1 for i in (0,1,n))+30 for n in (2,3)],
            'cameras':eyes,'materials':dict(Counter(add.values())),
            'worldRuntimeOrNodesAdded':False,'nativePlayVerified':False,'deploy':False}
    out.mkdir()
    with ZipFile(out/'Firedrain-Saddle-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Firedrain-Saddle-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(out/'Firedrain-Saddle-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(current),
            'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(current),'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Private terrain with no world metadata or runtime.')
    print(json.dumps({k:v for k,v in report.items() if k!='treads'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','masks','out'):p.add_argument(n,type=Path)
    a=p.parse_args();build(a.host,a.masks,a.out)
