"""One bounded dry catch apron for Tinefall's documented refuge-side gap."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from collections import deque
import math,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import clear,standable,walking
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt

ORIGINAL='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
V2='f614dfe4b6130f9cce06e9b7172dfc77f3a3118b44d59371c3cf0db1260f8278'
V3='c709e61ca34b85e7018f406d7e22867cbd9d075ef1f33e5752a9149cf4c7b78c'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-5.-3.mca'
E=(-2077,112,-1390);R=(-2085,108,-1390);S=(-2110,103,-1393);W=(-2102,104,-1389)
X=(-2084,106,-1393);EXIT=(-2088,107,-1399);OLD_LINK=(-2088,108,-1398)
CARD=((-1,0),(1,0),(0,-1),(0,1))
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def add_apron(old,w,M):
 h={}
 for x,y,z in w:
  if w[x,y,z] not in ('minecraft:spruce_leaves','minecraft:spruce_log'):h[x,z]=max(y,h.get((x,z),-200))
 d1=((-1,0),(1,0),(0,-1),(0,1))
 o={p[::2] for p in old}
 V={p[::2] for p in w}
 A={};extra={}
 # Sediment in the outside seam follows an irregular cross section;
 # its banks go under older blocks rather than replacing nursery stone.
 cross=((-1408,-2094,-2089,100),(-1405,-2100,-2087,102),(-1402,-2100,-2085,103),(-1399,-2097,-2081,104),(-1396,-2094,-2079,105),(-1393,-2090,-2079,104),(-1391,-2087,-2081,105),(-1389,-2086,-2084,103))
 for i in range(1,len(cross)):
  u,a,b,c=cross[i-1];v,d,e,f=cross[i]
  for z in range(u,v+1):
   t=(z-u)/(v-u);lo=round(a+t*(d-a));hi=round(b+t*(e-b));H=c+t*(f-c)
   for x in range(lo,hi+1):
    if (x,z) in V or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    if any((x+i,z+j) in o for i,j in d1):continue
    if (x,z)==(-2088,-1399):A[x,z]=106;continue
    side=[h[x+i,z+j] for i,j in d1 if (x+i,z+j) in h]
    val=round(H+.65*math.sin((x+z)*.41)+.4*math.cos(z*.29))
    if side:val=min(val,min(side)-2)
    A[x,z]=val
 # Path from the rescue ledge curves down into the raised silt then
 # back across to the fan; two nearby old escarpment cells remain.
 for x,z,y in ((-2087,-1399,105),(-2086,-1399,104),(-2085,-1398,104),(-2085,-1397,105),(-2085,-1396,105),(-2084,-1396,105),(-2084,-1395,105),(-2084,-1394,105),(-2084,-1393,105)):
  if (x,z) in A:
   side=[h[x+i,z+j] for i,j in d1 if (x+i,z+j) in h]
   A[x,z]=min(y,min(side)-2) if side else y
 for (x,z),y in A.items():
  grain=z+1395+.37*(x+2085);mat='tuff' if abs(grain)<2 else 'stone' if x<-2091 else 'andesite'
  for Y in range(87,y+1):extra[x,Y,z]='minecraft:'+(mat if Y>=y-1 else 'stone')
 return A,extra

def walkmap(w, start):
 q=deque([start]);d={start:0}
 while q:
  p=q.popleft();x,y,z=p
  for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
   for dy in (0,1,-1):
    n=x+dx,y+dy,z+dz
    if n in d or n[0]>=-2076 or not standable(w,n):continue
    if dy==1 and not clear(w,(x,y+2,z)):continue
    if dy==-1 and not clear(w,(n[0],y+1,n[2])):continue
    d[n]=d[p]+1;q.append(n)
 return d


def validate(old,w,m):
    A,new=add_apron(old,w,m)
    require(len(A)==155 and len(new)==2625 and not w.keys()&new.keys(),'Exact additive footprint drift')
    v=w|new
    prev=walkmap(w,E);post=walkmap(v,E)
    require(len(prev)==10103 and len(post)==10258 and all(post.get(p)==d for p,d in prev.items()),'A prior dry stance changed')
    require(all((x,y+1,z) in post for (x,z),y in A.items()),'An added column is a disconnected shelf')
    require(not any(p[::2]==X[::2] for p in w) and A[X[::2]]==105,'Former void was not caught at correct floor')
    require((X[0]-1,107,X[2]) in w,'Expected physical drop edge missing')
    links=[]
    for (x,z),y in A.items():
        for i,j in CARD:
            if (x+i,z+j) in A:continue
            for Y in (y,y+1,y+2):
                p=(x+i,Y,z+j)
                if not standable(w,p):continue
                if Y==y and not clear(v,(x+i,y+2,z+j)):continue
                if Y==y+2 and not clear(v,(x,y+3,z)):continue
                links.append(((x,y+1,z),p))
    require(links==[(EXIT,OLD_LINK)],'Catch apron has unexpected old walking entry')
    require(len(walking(v,X,EXIT))==11 and len(walking(v,R,X))==23,'Catch apron escape changed')
    def eye(p):return p[0]+.5,p[1]+1.62,p[2]+.5
    aim=(S[0]+.5,S[1]+.74,S[2]+.5)
    def screened(p):return any(q in v for q in grid_trace(eye(p),aim))
    ret=walking(v,W,R)
    require(len(ret)==19 and not screened(W) and all(screened(p) for p in ret[1:]),'Hunt sight or retreat changed')
    roots={p for p in new if any((p[0]+i,p[1],p[2]+j) in w for i,j in CARD)}
    connected=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=x+i,y+j,z+k
            if p in new and p not in connected:connected.add(p);q.append(p)
    require(len(connected)==len(new),'Unrooted catch apron voxel')
    return new,{'beforeReachableStances':len(prev),'afterReachableStances':len(post),'priorDistancesPreserved':len(prev),
                'newColumns':len(A),'newVoxels':len(new),'formerVoidLandingFeet':X,
                'dropFromNativeLip':2,'dryStepsLandingToOldLink':11,
                'dryStepsLandingToNewSideOfLink':10,'oldLinkFeet':OLD_LINK,'newLinkFeet':EXIT,
                'doglegRefugeFeet':R,'screenedRetreatLength':18,
                'visualApproval':False,'runtimeEnabled':False}
def build(previous,parent,mask,out=None,codec=None):
    source=digest(parent.read_bytes())
    require(digest(previous.read_bytes())==ORIGINAL and source in {V2,V3},'Original + exact V2/V3 review pins required')
    compressed=mask.read_bytes()
    require(digest(compressed)==MASK,'Wrong exact Articuno reserve')
    m=parse_masks(json.loads(gzip.decompress(compressed)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(previous) as old,ZipFile(parent) as z:
        q=load((old,z),(-2220,-1490,-2048,-1330))[1]
        new,p=validate(q[old],q[z],m)
        raw=z.read(REGION);base=records(raw);revised=dict(base);groups={}
        for (x,y,z0),kind in new.items():
            require((x//512,z0//512)==(-5,-3),'Nonlocal region')
            i=(x//16)%32+32*((z0//16)%32)
            groups.setdefault(i,{})[(x%16,y,z0%16)]=kind
        require(tuple(sorted(groups))==(284,285,286),'Catch apron touched unexpected native packets')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-5*32+i%32,-3*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(blocks.keys()&adds.keys()),'Preexisting voxel altered')
            expected=blocks|adds
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Catch apron native readback mismatch')
            revised[i]=encode(nbt);package_dry+=len(expected)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write failed')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'))
        row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Reviewed source statement does not match region')
        row['sha256']=digest(raw2);row['dry_blocks']+=len(new);row['chunks']+=diff
        hdr['dry_blocks']+=len(new);hdr['terrain_chunks']+=diff
        p.update({'parent':source,'original':ORIGINAL,'changedPackets':sorted(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['tinefallLeeRescueApronV4']=p
        if out:
            with ZipFile(out,'x') as dst:
                for n in sorted(hdr['regions']):
                    data=raw2 if n==REGION else z.read(n)
                    require(digest(data)==hdr['regions'][n]['sha256'],'Other region file changed')
                    zip_item(dst,n,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Tinefall Lee Additive Rescue Apron dry review. No installation or runtime.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{i:revised[i] for i in groups})
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(groups),'dry_blocks':package_dry,
                      'regions':{REGION:{'sha256':digest(part),'chunks':len(groups),'dry_blocks':package_dry}}}
                zip_item(dst,REGION,part)
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Mojang changed-packet codec verification only. Never mount.')
    return {**p,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('previous','parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
