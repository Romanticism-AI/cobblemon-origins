"""Private close-by Zapdos meadow distinct from the established Rushwater route."""
import argparse
from collections import Counter,deque
from gzip import decompress
import json
from math import hypot,exp
from pathlib import Path
from zipfile import ZipFile

from rimefold_basin import HOST,MASK,WORLD,digest,line,pinned,req,write_packets,zip_item
from galespine_lee_spall import records,payload,walk
from offline_anvil import parse_chunk,SECTOR
from sparse_world import parse_masks

REGION='region/r.1.0.mca'
SOURCE='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
HOME=(672,79,290)
N=(736,72,374)
S=(731,71,434)
A=(750,74,381)
B=(752,73,432)
NORTH=(N,(744,73,374),A)
SOUTH=(S,(742,72,434),B)
RIDGE=(A,(779,79,378),(815,83,391),(829,82,411),(819,80,430),(786,77,439),B)
HOLLOW=(A,(760,73,396),(773,72,410),(793,72,410),(799,73,417),(788,72,427),(768,73,430),B)
BANDS=((365,746,793),(379,748,817),(395,756,833),(410,752,848),
       (428,744,838),(441,743,816),(448,757,798))
CROWNS=((771,386,7),(775,390,6),(778,394,7),(789,420,6),(803,424,5),
        (792,430,7),(802,430,8),(813,407,5),(821,409,6))
RIBS=((804,382,4),(815,398,5),(827,423,3),(831,419,4),(813,437,4))
LOOM=(783,72,410)


def read(raw):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=32+i%32,i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True).items():
            cells[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return packets,cells


def new_footprint():
    return {(x,z) for (a,l,r),(b,k,s) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
            for x in range(round(l+(k-l)*(z-a)/(b-a)),round(r+(s-r)*(z-a)/(b-a))+1)}


def terrain(old,mask):
    paths=[line(p) for p in (NORTH,SOUTH,HOLLOW,RIDGE)]
    lower,upper=[{p[::2] for p in line_[5:-5]} for line_ in paths[2:]]
    req(not lower&upper,'lower and upper alternatives intersect away from their splits')
    f=new_footprint();old_columns={p[::2] for p in old};route={}
    for points in paths:
        for x,y,z in points: req(route.setdefault((x,z),y)==y,'two grades on one path column')
    route.pop(N[::2]);route.pop(S[::2])
    req(not (f|route.keys())&old_columns,'meadow or spur enters old occupied native column')
    nb=((1,0),(-1,0),(0,1),(0,-1))
    for x,z in route:
        if (x,z) in f:continue
        f.add((x,z))
        for a,b in nb:
            p=x+a,z+b
            if p in old_columns:continue
            if min(hypot(p[0]-q[0],p[1]-q[2]) for q in (N,S))>=4 and any(
                (p[0]+i,p[1]+j) in old_columns for i,j in nb):continue
            f.add(p)
    req(6100<len(f)<9500 and all((x//512,z//512)==(1,0) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in f),
        'meadow exceeds the authored first-tier reserve')
    touches={p for p in f if any((p[0]+a,p[1]+b) in old_columns for a,b in nb)}
    req(touches and all(min(hypot(p[0]-q[0],p[1]-q[2]) for q in (N,S))<4 for p in touches),
        'unsurveyed third contact on old freight bank')
    grading={}
    for (x,z),y in route.items():
        for a in range(-7,8):
            for b in range(-7,8):
                p=x+a,z+b;d=hypot(a,b)
                if p in f and d<=7:grading[p]=min((d,y),grading.get(p,(100,0)))
    top={};add={};moss=0
    drylower={y[::2] for y in paths[2]}
    for x,z in sorted(f):
        shank=13*exp(-((x-824)/29)**2-((z-398)/25)**2)
        bend=5*exp(-((x-788)/29)**2-((z-376)/19)**2)
        shelter=5*exp(-((x-766)/14)**2-((z-414)/18)**2)
        wash=2*exp(-((x-806+(z-427)*.43)/13)**2-((z-427)/21)**2)
        d,w=grading.get((x,z),(100,0));t=max(0,1-d/7)
        y=route.get((x,z),round((74+shank+bend-shelter-wash)*(1-t)+w*t))-1
        if (x,z) in route:mat='andesite' if (x,z) in drylower else 'polished_tuff'
        elif shelter>1.8 or (wash>1.5 and x<810):mat='moss_block';moss+=1
        elif shank>6 and abs(x-833)<9:mat='blackstone'
        elif bend>2.7 or shank>4:mat='basalt'
        elif wash>1.05:mat='clay'
        else:mat='tuff'
        top[x,z]=y
        for yy in range(y-(6 if (x,z) in route else 4),y):
            add[x,yy,z]='basalt' if yy<y-1 else 'tuff'
        add[x,y,z]=mat
    for x,z,h in RIBS:
        for i,k,a in ((0,0,h),(1,0,h-1),(0,1,h-2),(-1,0,1)):
            u,v=x+i,z+k
            req((u,v) in f and grading.get((u,v),(100,0))[0]>2.4,'raised rib blocks exact footsteps')
            for n in range(1,a+1):add[u,top[u,v]+n,v]='blackstone' if n==a else 'smooth_basalt'
    planted=0
    for num,(x,z,h) in enumerate(CROWNS):
        req((x,z) in f and grading.get((x,z),(100,0))[0]>4,'tree on the exact tread or entrance')
        ground=top[x,z];planted+=1
        for y in range(1,h+1):add[x,ground+y,z]='spruce_log'
        lean=(-1 if num%3 else 1)
        for height,width in ((h-3,2),(h-2,2),(h-1,1),(h,1),(h+1,0)):
            for a in range(-width,width+1):
                for b in range(-width,width+1):
                    p=(x+a+lean*(height>=h),z+b)
                    if abs(a)+abs(b)>width+1 or p not in f:continue
                    if grading.get(p,(100,0))[0]<2.5:continue
                    add.setdefault((p[0],ground+height,p[1]),'spruce_leaves')
    # Four deliberate basalt footings and a broken wind-measurement frame.
    # The long exposed east posts explain why this tucked meadow was surveyed.
    frame={}
    for x,z,h in ((778,407,6),(790,407,7),(778,413,4),(790,413,4)):
        req((x,z) in f and (x,z) not in route,'frame footing on path')
        for y in range(top[x,z]+1,73+h):
            frame[x,y,z]='polished_andesite' if y<73 else 'stripped_spruce_log'
    for x in range(778,791):
        if x>787:continue
        frame[x,78,407]='stripped_spruce_log'
        if x<=785:frame[x,77,408]='spruce_planks'
    for x in range(786,791):frame[x,79,407]='stripped_spruce_log'
    frame[787,78,407]='copper_block'
    frame[778,77,407]='copper_block'
    frame[784,77,406]='spruce_planks'
    frame[784,78,406]='stripped_spruce_log'
    frame[784,76,406]='spruce_planks'
    frame[790,76,413]='copper_block'
    # Test a stable connected sculpture, not floating plot props.
    background=(old|add).keys()-frame.keys()
    adjacent=(*( (i,0,k) for i,k in nb),(0,1,0),(0,-1,0))
    def faces(p):return [tuple(x+y for x,y in zip(p,v)) for v in adjacent]
    rooted={p for p in frame if any(q in background for q in faces(p))}
    q=deque(rooted)
    while q:
        for n in faces(q.popleft()):
            if n in frame and n not in rooted:rooted.add(n);q.append(n)
    req(rooted==frame.keys(),f'unsupported measurement furniture {sorted(frame.keys()-rooted)}')
    add.update(frame)
    outcome=old|add
    for p in paths:
        req(all((x,y-1,z) in outcome and all((x,y+n,z) not in outcome for n in range(3)) for x,y,z in p),
            'exact tread support/headroom')
        req(all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                all((u,min(y,b)+2,v) not in outcome for u,v in ((x,z),(a,c)))
                for (x,y,z),(a,b,c) in zip(p,p[1:])),'nonphysical jump/grade in meadow')
    old_legs=[walk(old,HOME,end) for end in (N,S)]
    req(all(original==walk(outcome,HOME,end) for original,end in zip(old_legs,(N,S))),
        'an original Stormlee path was retargeted')
    seen={A[::2]};q=deque(seen)
    while q:
        x,z=q.popleft()
        for a,b in nb:
            p=x+a,z+b
            if p in seen or p not in top or abs(top[p]-top[x,z])>1:continue
            if any((p[0],top[p]+1+h,p[1]) in outcome for h in (0,1)):continue
            seen.add(p);q.append(p)
    req(len(seen)>5700 and (lower|upper)<=seen,'unbalanced isolated meadow or path')
    return add,paths,f,seen,old_legs,moss,planted,len(frame)


def export(host,mask_file,dest):
    pinned(host.read_bytes(),HOST)
    mask=parse_masks(json.loads(decompress(pinned(mask_file.read_bytes(),MASK))))['zapdos']
    with ZipFile(host) as z:raw=pinned(z.read(WORLD+'/'+REGION),SOURCE)
    packets,old=read(raw)
    added,paths,field,connected,old_legs,moss,trees,frame=terrain(old,mask)
    req(not old.keys()&added.keys(),'previous occupied native block mutation')
    out,hits=write_packets(raw,packets,added)
    packed,decoded=read(out)
    previous=sum(v==packed[i] for i,v in packets.items())
    req(decoded==old|added and raw[SECTOR:2*SECTOR]==out[SECTOR:2*SECTOR] and len(packed)-previous==hits,
        'native packing mutated unreviewed blocks')
    report={'schema':'origins/private-leegrass-common/1','name':'Leegrass Common','landmark':'Lee Loom',
            'region':REGION,'host':HOST,'sourceRegion':SOURCE,'candidateRegion':digest(out),
            'savedNewColumns':len(field),'reachableNewFloor':len(connected),'newBlocks':len(added),
            'unchangedPreviousPackets':previous,'originalColumnsChanged':0,'newChunks':len(packed)-len(packets),
            'oldGateReachFromHome':[len(p)-1 for p in old_legs],'oldHomeFeet':HOME,'oldContacts':[N,S],
            'trialSegments':[len(p)-1 for p in paths],'trialRoutes':paths,'landmarkFeet':LOOM,
            'mossSurface':moss,'treesAuthored':trees,'frameVoxels':frame,'dryMaterials':dict(Counter(added.values())),
            'replacesRushwater':False,'hasSpawnResourceOrWorldPayout':False,'gameplayValidated':False}
    dest.mkdir()
    with ZipFile(dest/'Leegrass-Common-Private.zip','x') as z:
        zip_item(z,REGION,out);zip_item(z,'Leegrass-Common-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(dest/'Leegrass-Common-Anvil-Audit.zip','x') as z:
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(packed),
                 'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(packed),'dry_blocks':len(decoded),'sha256':digest(out)}}}
        zip_item(z,REGION,out);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Leegrass Common private terrain only. No server/world metadata/pack.')
    print(json.dumps({k:v for k,v in report.items() if k!='trialRoutes'},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','mask','dest'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.host,a.mask,a.dest)
