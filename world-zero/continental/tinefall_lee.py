"""Optional Articuno landform. Review-only, no spawn or installation."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from collections import Counter,deque
import math,gzip,json,sys
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,standable
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_windfold_grove import tree
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt

PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
OLD_REGION='f81163c528548846dea503f9d3456eef6fd773cf3f6d3406f322e2cb4bc92b0e'
REGION='region/r.-5.-3.mca'
PACKETS=(282,283,284,285,314,315,316,317,318,348,349)
BOX=(-2140,-1426,-2035,-1360)
CARDINAL=((-1,0),(1,0),(0,-1),(0,1))
def digest(data):
    return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def sculpt(w,m):
    own=lambda x,z:bool(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))
    orig={(x,z) for x,y,z in w};C={};S=(-2110,103,-1393);W=(-2102,104,-1389);F=(-2092,106,-1388);R=(-2085,108,-1390);E=(-2077,112,-1390);J=(-2127,105,-1403)
    paths=[]
    for row in [[(-2078,112,-1390),R,F,W,S,(-2118,103,-1398),J],[F,(-2100,109,-1383),(-2108,111,-1384),(-2118,110,-1389),(-2125,108,-1395),J]]:
     route=[]
     for (x,y,z),(X,Y,Z) in zip(row,row[1:]):
      n=abs(X-x)+abs(Z-z)
      for j in range(n+1):
       f=round(y+(Y-y)*j/n)
       require((x,z) not in C or C[x,z]==f,'Center height conflict')
       C[x,z]=f
       if route[-1:]!=[(x,f,z)]:route.append((x,f,z))
       if x!=X and (z==Z or j%2==0):x+=(X>x)-(X<x)
       elif z!=Z:z+=(Z>z)-(Z<z)
     paths.append(route)
    h={};mats={}
    for x in range(-2140,-2077):
     for z in range(-1420,-1368):
      if (x,z) in orig or not own(x,z):continue
      dis,(u,v)=min((math.hypot(x-u,z-v),(u,v)) for u,v in C);step=-2078-x
      lobe=2.1 if step<7 else 7+3.6*math.sin((step-7)/12.)+1.6*math.cos((z+1392)/7.)
      if dis>max(2.1,lobe):continue
      if (x,z)!=(-2078,-1390) and any((x+a,z+b) in orig for a,b in ((-1,0),(1,0),(0,-1),(0,1))):continue
      raise_=8*math.exp(-((z+1376-(x+2100)*.19)/4.5)**2-((x+2110)/17.)**2)
      high=C[u,v]-1+round(raise_+min(3,max(0,dis-2))*.66+math.sin((x+z)*.15)*min(2.2,dis*.35));h[x,z]=C.get((x,z),high+1)-1
      delta=z+1394-.33*(x+2108)
      mats[x,z]='calcite' if abs(delta)<2 and x<-2092 else 'andesite' if abs(delta+2)<3 and dis>1.1 else 'snow_block' if high>=111 and dis>2.2 else 'tuff' if dis<2 and z<-1390 else 'stone' if dis>4 else 'andesite'
    rib={(-2102,-1390):108,(-2102,-1391):109,(-2102,-1392):110,(-2102,-1393):109,(-2102,-1394):107,(-2101,-1390):108,(-2101,-1391):110,(-2101,-1392):110,(-2101,-1393):109,(-2101,-1394):107,(-2100,-1391):109,(-2100,-1392):109,(-2100,-1393):108,(-2100,-1394):107,(-2099,-1392):108,(-2099,-1393):108,(-2099,-1394):106,(-2103,-1392):109,(-2103,-1393):108,(-2103,-1394):107,(-2103,-1395):106}
    require(set(rib)<=set(h) and not set(rib)&set(C),'Rib out of scope')
    base=h.copy()
    a={**w}
    for (x,z),v in h.items():
     for y in range(v-max(11,min(25,v-87))+1,max(v,rib.get((x,z),v))+1):a[x,y,z]='minecraft:'+(mats[x,z] if y==v else 'andesite' if (x,z) in rib or y>v-4 else 'stone')
    protected={(x,y+i,z) for path in paths for x,y,z in path for i in range(-1,3)}
    planted={}
    def emit(x,y,z,name,priority):
     p=x,y,z
     if p in a or p in protected or (x//512,z//512)!=(-5,-3):return False
     if p not in planted or planted[p][0]<priority:planted[p]=priority,'minecraft:'+name
     return True
    for item in [(-2096,-1380,6,2,-1,-1,3,'flag'),(-2111,-1381,8,3,-2,1,4,'fork'),(-2124,-1406,5,2,-1,0,2,'flag')]:
     x,z=item[:2];y=h[x,z]
     require(max(abs(h[x+i,z+j]-y) for i,j in CARDINAL)<=2,'Tree unrooted')
     a[x,y,z]='minecraft:moss_block'
     tree(h,item,emit,set(C))
    require(Counter(r[1] for r in planted.values())=={'minecraft:spruce_leaves':79,'minecraft:spruce_log':37},'Tree structure drift')
    a.update((p,r[1]) for p,r in planted.items())
    eye=lambda p:(p[0]+.5,p[1]+1.62,p[2]+.5)
    def hit(q):return next((p for p in grid_trace(eye(q),(S[0]+.5,S[1]+.74,S[2]+.5)) if p in a),None)
    edge=lambda p,q:sum(abs(x-y) for x,y in zip(p[::2],q[::2]))==1 and abs(p[1]-q[1])<=1 and (p[1]==q[1] or all((x,y,z) not in a for x,y,z in [(p[0],max(p[1],q[1])+1,p[2]),(q[0],max(p[1],q[1])+1,q[2])]))
    for path in paths:
     require(all(standable(a,p) for p in path),'Center no longer clear')
     require(all(edge(p,q) for p,q in zip(path,path[1:])),'Planned center has non-walkable step')
    require(set(paths[0])&set(paths[1])=={F,(-2093,106,-1388),J},'Loop overlap drift')
    ret=walking(a,W,R)
    require(len(ret)==19 and hit(ret[0]) is None and all(hit(q) is not None for q in ret[1:]),'Retreat screen or dry path drift')
    require(len(walking(a,W,S))==13 and len(walking(a,E,S))==39,'Hunt leg changed')
    require(all(all((S[0]+i,S[1]+d,S[2]+j) not in a for d in (0,1,2)) and (S[0]+i,S[1]-1,S[2]+j) in a for i in (-1,0,1) for j in (-1,0,1)),'Habitat failed 9 floor/27 clear')
    require({(x,z) for x,z in h if any((x+i,z+j) in orig for i,j in CARDINAL)}=={(-2078,-1390)},'Old/new XZ adjacency changed')
    edge_x,ey,edge_z=E
    entry=(edge_x-1,ey,edge_z)
    require(standable(a,E) and standable(a,entry) and edge(E,entry),'Dry seam closed')
    require(a.keys()>=w.keys() and all(a[p]==v for p,v in w.items()),'Native old voxel modified')
    new={p:v for p,v in a.items() if p not in w}
    require(len(h)==1219 and len(new)==24477,'Exact terrain delta drift')
    return new,{'parent':PARENT,'region':REGION,'proposal':'Tinefall Lee · Sneasel F022 L5',
     'oldNativeVoxelsAltered':0,'newNativeColumns':len(h),'addedDryVoxels':len(new),
     'oldRoadFeet':(-2068,108,-1390),'oldRimFeet':E,'newEntryFeet':entry,
     'watchFeet':W,'habitatFeet':S,'retreatFeet':R,'retreatPath':ret,
     'treeCount':3,'lowerArm':paths[0][paths[0].index(F):],'upperArm':paths[1],
     'baselineRimDistances':{'Stillwing Sanctuary':2469,'Moraine Intake':584,'Iceglass Relay':1273},
     'proposedHabitatDistances':{'Stillwing Sanctuary':2507,'Moraine Intake':622,'Iceglass Relay':1311},
     'signedDistancesReplayed':False,'nativeMojangVerified':False,
     'visualApproval':False,'nativeClient':False,'runtimeEnabled':False}

def build(parent,mask,out,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong pinned Cindervein Combined archive')
    data=mask.read_bytes()
    require(digest(data)==MASK,'Wrong pinned continental mask')
    m=parse_masks(json.loads(gzip.decompress(data)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as src:
        raw=src.read(REGION)
        require(digest(raw)==OLD_REGION,'Wrong pinned Articuno region bytes')
        before=load((src,),BOX)[1][src]
        new,proof=sculpt(before,m)
        base=records(raw);packet_add={}
        for (x,y,z),kind in new.items():
            require((x//512,z//512)==(-5,-3),'Other region would be changed')
            index=(x//16)%32+32*((z//16)%32)
            packet_add.setdefault(index,{})[(x%16,y,z%16)]=kind
        require(tuple(sorted(packet_add))==PACKETS,'Unexpected packet plan')
        revised=dict(base);codec_dry=0
        for idx,addition in sorted(packet_add.items()):
            cx,cz=-5*32+idx%32,-3*32+idx//32
            old=parse_chunk(payload(base[idx]),cx,cz,**opts) if idx in base else {}
            require(not(old.keys()&addition.keys()),'Native packet overlaps older voxel')
            expected=old|addition;codec_dry+=len(expected)
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Native packet round-trip mismatch')
            revised[idx]=encode(nbt)
        tile=rebuild_region(raw,revised)
        require(records(tile)==revised,'Rebuilt region bytes have packet drift')
        require(all(revised[i]==p for i,p in base.items() if i not in packet_add),'Unrelated native packets drift')
        added_chunks=len(revised)-len(base)
        hdr=json.loads(src.read('geometry-receipt.json'))
        stamp=hdr['regions'][REGION]
        require(stamp['sha256']==OLD_REGION,'Native receipt points to different base')
        stamp['sha256']=digest(tile)
        stamp['chunks']+=added_chunks;hdr['terrain_chunks']+=added_chunks
        stamp['dry_blocks']+=len(new);hdr['dry_blocks']+=len(new)
        proof.update({'changedPackets':list(PACKETS),'newPackets':added_chunks,'exactRegionSHA256':stamp['sha256']})
        hdr['composition']['tinefallLee']=proof
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=tile if name==REGION else src.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region differs')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Tinefall Lee review. No installation, spawning, capture, rewards or ore nodes.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{i:revised[i] for i in PACKETS})
                zip_item(dst,REGION,part)
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1',
                    'regions':{REGION:{'sha256':digest(part),'chunks':len(PACKETS),'dry_blocks':codec_dry}},
                    'terrain_chunks':len(PACKETS),'dry_blocks':codec_dry}
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Offline codec fixture only; never install.\n')
    return {**proof,'outputSha256':digest(out.read_bytes()) if out else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
