"""Zapdos pre-freight East Shoulder. Exact review-only alternative lane."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque,Counter
from hashlib import sha256
from math import sin,cos,exp,hypot
import gzip,json,sys,math
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,clear,standable
from sparse_world import parse_masks
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='1720f2ee1037248a58862fe2beb3f8ce3a7768ff23bb58d8d381942d9dafe8b6'
REGION='region/r.2.0.mca'
BOX=(1160,351,1290,474)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
D4=((-1,0),(1,0),(0,-1),(0,1)); N=(1216,66,394);S=(1227,63,438);N0=(1217,66,394);S0=(1228,63,438)
R=(1202,68,410)
PATH=(N0,(1224,66,397),(1229,67,399),(1239,70,406),(1244,69,416),(1243,68,426),(1238,66,432),(1232,64,436),S0)
def center(row):
 out={}
 for (x,y,z),(X,Y,Z) in zip(row,row[1:]):
  n=abs(X-x)+abs(Z-z)
  for j in range(n+1):
   yy=round(y+(Y-y)*j/n)
   assert out.get((x,z),yy)==yy
   out[x,z]=yy
   if x!=X and (z==Z or j%2==0):x+=(X>x)-(X<x)
   elif z!=Z:z+=(Z>z)-(Z<z)
 return out
def shoulder(w,M):
 H={}
 for x,y,z in w:
  if w[x,y,z] not in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}:H[x,z]=max(y,H.get((x,z),-255))
 occupied={p[::2] for p in w}
 C=center(PATH)
 P=((386,1215,1234,(63,65,67,67,62)),(394,1214,1252,(64,64,67,69,63)),
 (403,1210,1257,(61,62,68,71,64)),(412,1209,1264,(58,57,62,71,63)),(419,1210,1266,(59,58,63,70,64)),
 (428,1219,1260,(61,62,65,69,64)),(438,1225,1253,(61,64,66,68,63)),(449,1222,1246,(60,63,64,65,62)))
 h={};mat={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   ys=[a+(b-a)*t for a,b in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    p=x,z
    if p in occupied or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    u=4*(x-lo)/(hi-lo);k=min(3,int(u));h0=ys[k]+(u-k)*(ys[k+1]-ys[k])
    scour=x-1228-.26*(z-412)-1.8*math.sin((z-401)*.14)
    bank=h0+.80*math.sin(.24*x-.16*z)+.52*math.cos(.36*z+.11*x)
    bank-=3.2*math.exp(-(scour/5.)**2-((z-414)/20)**2)
    d,(u,v)=min((math.hypot(x-i,z-j),(i,j)) for i,j in C)
    blend=min(1,max(0,(d-1)/6))
    y=round((1-blend)*(C[u,v]-1)+blend*bank)
    if x<1235 and 412<=z<=418:
     cross_height={412:57,413:57,414:52,415:53,416:54,417:55,418:56}[z]
     y=min(y,cross_height) if z>=414 else 57
    if p in C:y=C[p]-1
    near=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
    if near and p not in (N0[::2],S0[::2]):y=min(y,min(near)-2)
    h[p]=y
    shear=y-(63+.06*(x-1230)-.11*(z-416))
    if y<=60 or (abs(scour)<2 and y<64):cap='clay'
    elif abs(scour)>2.6 and y<65 and abs(scour)<7.5 and 401<z<439:cap='moss_block'
    elif shear>4.1 and x>1244 and z<432:cap='andesite'
    elif abs(shear)<.80 and abs(scour)>14:cap='basalt'
    else:cap='tuff' if d<8 or y<68 else 'andesite'
    mat[p]=cap
 assert set(C)<=set(h),set(C)-set(h)
 n={}
 for (x,z),y in h.items():
  # A weathered tuff bed strikes obliquely through the clay, rather than
  # replacing entire constant-elevation sheets with single materials.
  mid=1228+.26*(z-412)+1.8*math.sin((z-401)*.14)
  c=x-mid
  slope=max((abs(y-h[x+i,z+j]) for i,j in D4 if (x+i,z+j) in h),default=0)
  bed_phase=y-(59.6+.065*(x-1230)-.16*(z-415))
  if mat[x,z]=='clay':
   if abs(c)<2.2 and slope<=1 and (z<=407 or z>=423):mat[x,z]='clay' if 416+abs(c)*4<=z<=428 else 'andesite'
   elif slope<=1 and abs(c)<7 and 405<=z<=436:mat[x,z]='cyan_terracotta'
   else:mat[x,z]='tuff' if bed_phase%3.4>0.9 else 'andesite'
  elif mat[x,z]=='moss_block':
   # Stay in the concave damp apron, not continuous moss blankets.
   if not (slope<=1 and (abs(c-4.5+.06*(z-420))<1.7 or abs(c+5.1)<.85)):
    mat[x,z]='tuff'
  for Y in range(min(49,y-12),y+1):
   face_phase=Y-(59.6+.065*(x-1230)-.16*(z-415))
   if Y==y:material=mat[x,z]
   elif Y>y-5 and face_phase%3.4<.95:material='andesite'
   else:material='tuff' if Y>y-4 else 'stone'
   n[x,Y,z]='minecraft:'+material
 # Damp tuft clusters follow the widening shelf; avoid center path.
 for x,z,rx,rz in ((1223,401,5,4),(1230,425,5,5),(1232,439,6,4),(1247,417,5,6),(1250,427,4,6),(1242,390,5,3)):
  for i in range(-rx,rx+1):
   for j in range(-rz,rz+1):
    p=x+i,z+j
    if p not in h or p in C or any((p[0]+u,p[1]+v) in C for u,v in D4):continue
    taper=(i/rx)**2+(j/rz)**2
    if taper>=1.0 or h[p]>67 or (i+3*j)%7 not in (1,2):continue
    if mat[p] not in {'moss_block','clay','tuff','cyan_terracotta'}:continue
    n[p[0],h[p]+1,p[1]]='minecraft:fern' if (2*i+j)%4==0 else 'minecraft:short_grass'
 # The benches above the incision retain scrub. Nothing is planted in
 # the channel floor, at the exposed crest, or on the high foot traverse.
 # Each tuple is the rooted stem, followed by two individually raised branches.
 canopy=((1222,405,(-2,1,5),(3,1,5),0),
         (1225,406,(-1,2,4),(2,-1,5),1),
         (1234,421,(-2,2,6),(3,2,5),2),
         (1246,433,(-3,1,4),(3,-2,6),1))
 def woody(p,typ):
  x,Y,z=p
  if (x,z) not in h or Y<=h[x,z] or (x,z) in C and Y<=h[x,z]+3:return
  if typ=='spruce_leaves' and n.get(p)=='minecraft:spruce_log':return
  n[p]='minecraft:'+typ
 for x,z,a,b,shape in canopy:
  y=h[x,z]
  assert max(abs(y-h[x+i,z+j]) for i,j in D4)<=2
  assert min(abs(x-u)+abs(z-v) for u,v in C)>=4
  for Y in range(1,6):woody((x,y+Y,z),'spruce_log')
  for ix,iz,iy in (a,b):
   X,Z=x,z;level=4
   for j in range(1,abs(ix)+1):
    next_level=min(iy,3+j)
    for blend in range(min(level,next_level),max(level,next_level)+1):woody((X,y+blend,Z),'spruce_log')
    level=next_level;X+=1 if ix>0 else -1;woody((X,y+level,Z),'spruce_log')
   for blend in range(min(level,iy),max(level,iy)+1):woody((X,y+blend,Z),'spruce_log')
   for j in range(abs(iz)):
    Z+=1 if iz>0 else -1;woody((X,y+iy,Z),'spruce_log')
   for k,(wx,wz) in enumerate(((2,2),(3,2),(2,1),(1,1))):
    for u in range(-wx,wx+1):
     for v in range(-wz,wz+1):
      d=(u/wx)**2+(v/wz)**2
      if d>1.04 or (d>.56 and (u*19+v*23+shape+21*k)%7 in (0,1)):continue
      dy=k-1 if shape==1 else k
      woody((X+u,y+iy+dy,Z+v),'spruce_leaves')
  woody((x,y+6,z),'spruce_leaves')
  woody((x+1,y+6,z),'spruce_leaves')
 # No detached wood or canopies are admitted after terrain clipping.
 roots={(x,h[x,z]+1,z) for x,z,*_ in canopy};D6=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
 for species in ({'minecraft:spruce_log'},{'minecraft:spruce_log','minecraft:spruce_leaves'}):
  stems={p for p,k in n.items() if k in species};require(roots<=stems,'Scrub root missing')
  seen=set(roots);queue=deque(roots)
  while queue:
   x,Y,z=queue.popleft()
   for i,j,k in D6:
    p=x+i,Y+j,z+k
    if p in stems and p not in seen:seen.add(p);queue.append(p)
  require(seen==stems,'Brush grew a detached segment')
 return h,n,H
def leg(w,p,q):
 x,y,z=p;u,v,J=q
 return abs(x-u)+abs(z-J)==1 and abs(y-v)<=1 and standable(w,p) and standable(w,q) and (y>=v or clear(w,(x,y+2,z))) and (y<=v or clear(w,(u,y+1,J)))
def browse(w,start):
 q=deque([start]);d={start:0}
 while q:
  x,y,z=p=q.popleft()
  for i,j in D4:
   for dY in (0,1,-1):
    t=x+i,y+dY,z+j
    if t not in d and leg(w,p,t):d[t]=d[p]+1;q.append(t)
 return d

def verify(w,h,n,H):
 a=w|n
 require(not (w.keys() & n.keys()),'Old native voxel overwritten')
 require(len(h)==2367,'Exact terrain occupation changed')
 p0=(1229,53,414)
 old=browse(w,R); new=browse(a,R)
 require(len(old)==4896 and len(new)>=7200 and all(new.get(p)==d for p,d in old.items()),'Old stance distances changed')
 links=[]
 for (x,z),Y in h.items():
  for i,j in D4:
   if (x+i,z+j) not in H:continue
   p=(x,Y+1,z)
   for yy in range(Y,Y+3):
    q=(x+i,yy,z+j)
    if leg(a,p,q):links.append((p,q))
 require(sorted(links)==sorted(((N0,N),(S0,S))),'Native links changed')
 original=len(walking(w,N,S))-1; final=len(walking(a,N,S))-1
 internal=len(walking(a,N0,S0,forbidden=set(H)))-1
 require((original,final,internal)==(67,67,77),'No-shortcut check failed')
 require(len(walking(a,p0,S0))-1==25,'Incision recovery changed')
 roots={(x,z) for x,z in h if any((x+i,Y,z+j) in w for i,j in D4 for Y in range(min(49,h[x,z]-12),h[x,z]+1))}
 seen=set(roots); queue=deque(roots)
 while queue:
  x,z=queue.popleft()
  for i,j in D4:
   u,v=x+i,z+j
   if (u,v) in h and (u,v) not in seen and max(min(49,h[x,z]-12),min(49,h[u,v]-12))<=min(h[x,z],h[u,v]):
    seen.add((u,v));queue.append((u,v))
 require(len(seen)==len(h),'Physically detached shoulder columns')
 return {'parent':PARENT,'originalRegionSHA256':SOURCE,'newColumns':len(h),'addedNativeVoxels':len(n),'rootColumns':len(roots),
  'oldLocalDistancesExact':len(old),'newReachableDryStances':len(new)-len(old),'nativeLinks':links,
  'oldRimToRimDrySteps':original,'finalRimToRimDrySteps':final,'alternativeDrySteps':internal+2,
  'scourFooting':p0,'scourToSouthSeamDrySteps':25,'materials':dict(Counter(n.values())),'visualApproval':False,'runtimeEnabled':False}

def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['zapdos']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact old Zapdos region changed')
        w=load((z,),BOX)[1][z]
        h,n,H=shoulder(w,m)
        p=verify(w,h,n,H)
        base=records(raw);revised=dict(base);groups={}
        for (x,Y,z0),material in n.items():
            require((x//512,z0//512)==(2,0),'Other region would be affected')
            groups.setdefault(x//16%32+32*(z0//16%32),{})[x%16,Y,z0%16]=material
        require(len(groups)==19,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=2*32+i%32,i//32
            old=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(old.keys()&adds.keys()),'Existing native packet voxel altered')
            full=old|adds
            nbt=chunk_nbt(cx,cz,full,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==full,'Native packet roundtrip mismatch')
            revised[i]=encode(nbt);package_dry+=len(full)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write invalid')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'));row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Wrong predecessor receipt scope')
        row['sha256']=digest(raw2);row['dry_blocks']+=p['addedNativeVoxels'];row['chunks']+=diff
        hdr['dry_blocks']+=p['addedNativeVoxels'];hdr['terrain_chunks']+=diff
        p.update({'changedPackets':len(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['prefreightEastShoulderV3']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Zapdos pre-freight East Shoulder dry landform review. No installation or runtime.')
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
