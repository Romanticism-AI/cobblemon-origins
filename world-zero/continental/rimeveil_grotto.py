"""Rimeveil Grotto: optional physical Articuno glacier cavity, inactive."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from hashlib import sha256
import math,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,clear,standable
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='f79aa3817abaaa49bb18ee9784939cc1c46bb35143b281794b5f9be64da3c7c3'
REGION='region/r.-2.-5.mca'
BOX=(-1024,-2520,-915,-2407)
ROAD_ACTUAL=(-980,150,-2468)
PACKETS=[193,194,195,196,226,227,228]
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def fw(p):
    x,y,z=p
    return (-969+x+965,y-24,-2462-z-2482)
def inv(p):
    x,y,z=p
    return (-965+x+969,y+24,-2482-z-2462)
E=(-965,173,-2482);ROAD=(-984,160,-2476);MOUTH=(-965,173,-2485);R=(-965,173,-2486);W=(-962,172,-2489);S=(-955,170,-2494)
D4=((-1,0),(1,0),(0,-1),(0,1))
PATH=[(-965,173,-2483),MOUTH,R,(-965,173,-2488),W,(-957,171,-2492),S]
def center(row):
 out={}
 for (x,y,z),(X,Y,Z) in zip(row,row[1:]):
  n=abs(X-x)+abs(Z-z)
  for j in range(n+1):
   yy=round(y+(Y-y)*j/n)
   assert out.get((x,z),yy)==yy,((x,z),yy,out.get((x,z)))
   out[x,z]=yy
   if x!=X and (z==Z or j%2==0):x+=(X>x)-(X<x)
   elif z!=Z:z+=(Z>z)-(Z<z)
 return out
def grotto(w,own):
 H={}
 for x,y,z in w:
  if w[x,y,z] not in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}:H[x,z]=max(y,H.get((x,z),-255))
 occupied={p[::2] for p in w}
 C=center(PATH)
 P=((-2498,-991,-940,(163,167,168,168,163)),(-2496,-992,-936,(169,175,179,179,167)),(-2494,-992,-937,(173,177,184,181,170)),(-2492,-989,-940,(169,181,184,182,170)),(-2490,-990,-942,(171,184,184,181,171)),(-2488,-988,-943,(181,183,185,178,171)),(-2486,-984,-943,(173,175,184,175,169)),(-2484,-980,-948,(171,175,176,176,169)),(-2483,-976,-952,(171,172,172,176,169)),(-2482,-969,-954,(169,170,171,174,168)))
 h={};mat={};air={};rhos={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   levels=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    k=x,z
    if k in occupied or not own(x,z):continue
    u=(x-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=levels[j]+r*(levels[j+1]-levels[j])
    bank+=.86*math.sin(x*.31-z*.126)+.60*math.cos((z+x*.34)*.22)
    d,(U,V)=min((math.hypot(x-u,z-v),(u,v)) for u,v in C)
    dB=math.hypot((x-S[0])*.79,(z-S[2])*1.21)
    val=round(bank)
    near=[H[(x+a,z+b)] for a,b in D4 if (x+a,z+b) in H]
    if near:val=min(val,min(near)-2)
    step=C[U,V]
    radius=2.25 if V>-2488 else 2.75
    if d<=radius or dB<=4.05:
     opening=z>=-2487 and x<=-964
     if dB<=2.1:step=S[1]
     n=3 if d>2.0 and dB>2.3 else 4 + (dB<2.6 and z<-2490)
     if k in C:step=C[k]
     if opening:val=step-1
     else:air[k]=(step,step+n)
    elif z>=-2487 and d<=5:
     val=max(val,step-round(d)+1)
    if k==(-965,-2483):val=172
    elif near:val=min(val,min(near)-2)
    h[k]=val
    band=val-(175+.10*(x+965)+.13*(z+2490))
    if val>=176 and z<-2484 and not(-3<band<-.7):cap='snow_block'
    elif d<4 and z>=-2489:cap='tuff'
    elif -1.6<band<-.2 and x>-976:cap='calcite'
    elif d<=6 and z<-2487:cap='andesite'
    else:cap='stone'
    mat[k]=cap
 assert C.keys()<=h.keys(), set(C)-set(h)
 new={}
 for (x,z),y in h.items():
  for Y in range(min(147,y-15),y+1):
   o=air.get((x,z))
   if o and o[0]<=Y<o[1]:continue
   strata=Y-(170+.155*(x+960)+.21*(z+2491))
   exposed_inner=o and (Y==o[0]-1 or Y==o[1])
   mat0=mat[x,z] if Y==y else 'tuff' if exposed_inner and strata<.1 else 'calcite' if abs(strata)<.7 and x>-974 else 'andesite' if Y>y-6 or exposed_inner else 'stone'
   new[x,Y,z]='minecraft:'+mat0
 # Two wind-carved ceiling teeth and the larger split ice curtain.
 # Never change a host-world voxel or solidify the signed center.
 spall={(-964,-2490):(174,176),(-963,-2488):(173,177),(-963,-2487):(173,177),(-963,-2486):(173,177),
  (-956,-2494):(173,175),(-954,-2492):(173,175)}
 for k,(tip,root) in spall.items():
  x,z=k
  if k in C or (x,root,z) not in new:continue
  for Y in range(tip,root):
   p=x,Y,z
   if p in w or p in new:continue
   new[p]='minecraft:blue_ice' if Y==tip and tip+2<root else 'minecraft:packed_ice'
 for Y in (174,175):
  p=(-963,Y,-2489)
  assert p not in w and p not in new and (-963,176,-2489) in new
  new[p]='minecraft:packed_ice'
 return h,new,C,air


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

def sculpt(original,m):
    world={inv(p):kind for p,kind in original.items()}
    def own(x,z):
        X,_,Z=fw((x,0,z))
        return bool(m.get((X//16,Z//16),(0,)*16)[Z%16]&(1<<(X%16)))
    hh,add,centers,air=grotto(world,own)
    new={fw(p):kind for p,kind in add.items()}
    a=original|new
    hx={fw((x,y,z))[::2]:y-24 for (x,z),y in hh.items()}
    require(len(hx)==495 and len(new)==15332 and len(air)==98 and not(new.keys()&original.keys()),'Exact new cavity footprint changed')
    e,mouth,r,watch,bed=map(fw,(E,MOUTH,R,W,S))
    contacts=set();links=[]
    oldxz={p[::2] for p in original}
    for (x,z),Y in hx.items():
        for i,j in D4:
            if (x+i,z+j) in oldxz:
                contacts.add((x,z))
                for y2 in range(Y,Y+3):
                    p=(x,Y+1,z);q=(x+i,y2,z+j)
                    if leg(a,p,q):links.append((p,q))
    require(links==[((-969,149,-2461),e)] and len(contacts)==62,'A second dry connection or missing isolated approach')
    roots={p for p in new if any((p[0]+i,p[1],p[2]+j) in original for i,j in D4)}
    seen=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=x+i,y+j,z+k
            if p in new and p not in seen:seen.add(p);q.append(p)
    require(len(seen)==len(new),'Unrooted cavity voxels')
    b=browse(original,ROAD_ACTUAL);d=browse(a,ROAD_ACTUAL)
    require(len(b)==3142 and len(d)==3280 and all(d.get(p)==k for p,k in b.items()),'Preexisting stance graph changed')
    ret=walking(a,watch,e)
    require(d[e]==19 and d[bed]==41 and len(ret)==11 and len(walking(a,watch,bed))==13,'Dry cave distances drift')
    aim=(bed[0]+.5,bed[1]+.80,bed[2]+.5)
    def hit(p):
        eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
        return next((k for k in grid_trace(eye,aim) if k in a),None)
    require(all(hit(p) is None for p in ret[:3]) and all(hit(p) is not None for p in ret[3:]),'Cavity screen changed')
    def over(x,y,z):
        return any((x,y+k,z) in a for k in range(3,8))
    require(all((bed[0]+i,bed[1]-1,bed[2]+j) in a
      and all((bed[0]+i,bed[1]+k,bed[2]+j) not in a for k in range(3))
      and over(bed[0]+i,bed[1],bed[2]+j)
      for i in (-1,0,1) for j in (-1,0,1)),'Chamber floor/clearance/real ceiling is invalid')
    require(all(standable(a,fw((x,y,z))) for (x,z),y in centers.items()),'Center trail collision')
    return new,{'parent':PARENT,'oldRegionSHA256':SOURCE,'proposal':'Rimeveil Grotto · Misdreavus F015 L9',
      'actualSignedRoadFeet':ROAD_ACTUAL,'oldRimFeet':e,'newSeamFeet':(-969,149,-2461),
      'mouthFeet':mouth,'porchFeet':r,'watchFeet':watch,'bedFeet':bed,'positiveBedRay':True,
      'newColumns':len(hx),'addedDryVoxels':len(new),'oldLocalDistancesExact':len(b),
      'newLocalReachableStances':len(d)-len(b),'oldNativeGroundContactColumns':len(contacts),
      'oldRoadToBed':41,'firstScreenedRetreatStep':3,'screenedRetreatPath':ret,
      'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact inherited region bytes changed')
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
        p.update({'changedPackets':sorted(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['rimeveilGrotto']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Rimeveil Grotto dry habitat review. No installation or runtime.')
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
