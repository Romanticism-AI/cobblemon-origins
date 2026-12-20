"""Rimeveil west moraine: one grounded continuation of the adjacent ridge."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from hashlib import sha256
import math,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import clear,standable
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
V2='38ef4ff184fe9165367cae359613b63431d670e1a036bef94deb5459318a0712'
V3='0c8f3757f4a1bfce4489a01d5b9db23702c78b0d1982886f9f62e832c5d08c10'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE={V2:'961e74672df4b3a5354e4441ec12b9ecc36d2d331fc4b39582055f7ccc011c28',
        V3:'65b87a173724a1a82f6c9ae3b24528e81ef39a041a8d82858b323e371fa1a16c'}
REGION='region/r.-2.-5.mca'
BOX=(-1024,-2528,-901,-2410)
PACKETS=[160,161,162,192,193,194,224]
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
D4=((-1,0),(1,0),(0,-1),(0,1))
OLD=(-1004,144,-2468);NEW=(-1004,144,-2467);ROAD=(-1004,144,-2469)
def bank(w,m):
 H={}
 for x,y,z in w:H[x,z]=max(y,H.get((x,z),-355))
 P=((-2467,-1022,-995,(140,143,143,143,141)),(-2465,-1023,-987,(140,142,145,143,140)),
 (-2463,-1023,-979,(142,144,146,143,141)),(-2459,-1023,-974,(145,146,145,142,143)),
 (-2455,-1021,-973,(144,145,143,139,141)),(-2451,-1018,-976,(141,141,137,138,139)),
 (-2448,-1015,-982,(139,138,134,136,138)),(-2446,-1011,-989,(136,136,133,134,136)))
 h={};n={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   ys=[a+(b-a)*t for a,b in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    p=x,z
    if p in H or not m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    t=4*(x-lo)/(hi-lo);k=min(3,int(t));y=ys[k]+(t-k)*(ys[k+1]-ys[k])
    drift=x+994-.89*(z+2458)+3.2*math.sin((z+2456)*.218)
    y+=1.22*math.sin(x*.228-z*.238)+.52*math.cos((x+z)*.29)-2.55*math.exp(-(drift/5.3)**2)
    near=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
    y=round(y)
    if p==NEW[::2]:y=NEW[1]-1
    elif near:y=min(y,min(near)-2)
    h[p]=y
    # Receding glacial toe exposes a bedding plane that dips gently
    # toward the bottom of the existing defile, with a low tuff wash.
    fault=y-(141.75+.088*(x+1001)+.17*(z+2464))
    cap=('tuff' if abs(drift)<4.3 else 'snow_block' if y>145 and drift<-6
          else 'calcite' if abs(fault)<.64 and drift>5 else 'diorite' if abs(fault)<2.1 and drift>5
          else 'andesite' if y>138 else 'stone')
    for Y in range(min(115,y-16),y+1):
     kind=cap if Y==y else 'tuff' if abs(Y-y-1+fault)<.63 and Y>y-10 else 'andesite' if Y>y-4 else 'stone'
     n[x,Y,z]='minecraft:'+kind
 return h,n,H

def leg(w,p,q):
 x,y,z=p;u,v,J=q
 return abs(x-u)+abs(z-J)==1 and abs(y-v)<=1 and standable(w,p) and standable(w,q) and (y>=v or clear(w,(x,y+2,z))) and (y<=v or clear(w,(u,y+1,J)))

def browse(w,start):
 q=deque([start]);d={start:0}
 while q:
  x,y,z=p=q.popleft()
  for i,j in D4:
   for dy in (0,1,-1):
    t=x+i,y+dy,z+j
    if t not in d and leg(w,p,t):d[t]=d[p]+1;q.append(t)
 return d

def sculpt(w,m):
    h,n,H=bank(w,m);a=w|n
    require(len(h)==438 and len(n)==12685 and not(n.keys()&w.keys()),'Unknown footprint or older voxel affected')
    links=[]
    for (x,z),Y in h.items():
        for i,j in D4:
            if (x+i,z+j) in H:
                for y2 in range(Y,Y+3):
                    p=(x,Y+1,z);q=(x+i,y2,z+j)
                    if leg(a,p,q):links.append((p,q))
    require(links==[(NEW,OLD)],'Changed optional dry edge')
    pre=browse(w,ROAD);post=browse(a,ROAD)
    require(len(pre)==3924 and len(post)==4354 and all(post.get(p)==k for p,k in pre.items()),'Preceding dry stance distance changed')
    roots={p for p in n if any((p[0]+i,p[1],p[2]+j) in w for i,j in D4)}
    seen=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=x+i,y+j,z+k
            if p in n and p not in seen:seen.add(p);q.append(p)
    require(len(seen)==len(n),'Detached material mass')
    contact=sum(any((x+i,z+j) in H for i,j in D4) for x,z in h)
    require(contact==90,'Unexpected grounding edges')
    c=(-1004.5,141,-2454.5)
    eye=(ROAD[0]+.5,ROAD[1]+1.62,ROAD[2]+.5)
    hits=tuple(next((p for p in grid_trace(eye,c) if p in v),None) for v in (w,a))
    require(hits==((-1004,143,-2462),(-1004,144,-2465)),'Through-way matched ray changed')
    return n,{'oldContactColumns':90,'priorReachabilityExact':len(pre),'newDryStances':len(post)-len(pre),
              'oldRimFeet':OLD,'newLipFeet':NEW,'campaignRoadFeet':ROAD,'newColumns':len(h),
              'addedDryVoxels':len(n),'matchedNativeRoadDownSlopeRay':hits,
              'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    source=digest(parent.read_bytes())
    require(source in SOURCE,'Wrong exact Rimeveil V2 or V3 parent archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE[source],'Exact inherited region bytes changed')
        w=load((z,),BOX)[1][z]
        new,p=sculpt(w,m)
        base=records(raw);revised=dict(base);groups={}
        for (x,y,j),kind in new.items():
            require((x//512,j//512)==(-2,-5),'Nonlocal native region')
            groups.setdefault(x//16%32+32*(j//16%32),{})[(x%16,y,j%16)]=kind
        require(sorted(groups)==PACKETS,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-2*32+i%32,-5*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(blocks.keys()&adds.keys()),'Preexisting voxel altered')
            expected=blocks|adds
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Native packet readback mismatch')
            revised[i]=encode(nbt);package_dry+=len(expected)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write failed')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'))
        row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Reviewed source statement does not match region')
        row['sha256']=digest(raw2);row['dry_blocks']+=len(new);row['chunks']+=diff
        hdr['dry_blocks']+=len(new);hdr['terrain_chunks']+=diff
        p.update({'parent':source,'oldRegionSHA256':SOURCE[source],'changedPackets':sorted(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['rimeveilWestContinuityV4']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Rimeveil west continuity dry habitat review. No installation or runtime.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{i:revised[i] for i in groups})
                r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(groups),'dry_blocks':package_dry,
                   'regions':{REGION:{'sha256':digest(part),'chunks':len(groups),'dry_blocks':package_dry}}}
                zip_item(dst,REGION,part)
                zip_item(dst,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Mojang changed-packet codec verification only. Never mount.')
    return {**p,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
