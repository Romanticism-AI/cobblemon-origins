"""Needlewind Crag: optional upper Articuno habitat geometry, inactive."""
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
SOURCE='c8fb7c1ae200e303215b26d352859fadde60e80d2c36f354e58bfd0e1a272c70'
REGION='region/r.-3.-4.mca'
BOX=(-1511,-2035,-1427,-1953)
PACKETS=[67,68,99,100,101,132,133,165]
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
ROAD=(-1482,126,-1983);E=(-1470,137,-1995);R=(-1465,136,-1995);W=(-1462,136,-1990);S=(-1458,136,-1985);J=(-1454,135,-1984)
D4=((-1,0),(1,0),(0,-1),(0,1))
PATH=[(-1469,137,-1995),R,(-1463,136,-1993),W,S,(-1456,135,-1985),J]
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
def needle(w,M):
 H={}
 for x,y,z in w:
  if w[x,y,z] not in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}:H[x,z]=max(y,H.get((x,z),-255))
 occupied={p[::2] for p in w}
 C=center(PATH)
 P=((-2011,-1478,-1467,(125,125,127,127,125)),(-2007,-1479,-1462,(128,132,133,130,129)),
   (-2003,-1478,-1456,(131,135,141,137,129)),(-1998,-1475,-1453,(133,138,144,140,129)),
   (-1994,-1475,-1452,(132,135,142,141,129)),(-1990,-1471,-1450,(131,135,140,139,128)),
   (-1986,-1469,-1447,(132,135,138,142,128)),(-1981,-1468,-1445,(133,135,140,142,127)),
   (-1977,-1465,-1444,(132,134,138,139,126)),(-1972,-1460,-1444,(131,136,137,136,126)),
   (-1968,-1456,-1448,(127,127,130,131,127)))
 h={};mat={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   levels=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    k=x,z
    if k in occupied or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    u=(x-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=levels[j]+r*(levels[j+1]-levels[j])
    fold=x+1458+.27*(z+1984)
    bank+=1.55*math.sin(x*.22-z*.18)+.76*math.cos((z+x*.34)*.20)
    d,(U,V)=min((math.hypot(x-u,z-v),(u,v)) for u,v in C)
    blend=max(0,min(1,(d-1)/4.5))
    y=round((1-blend)*(C[U,V]-1)+blend*bank)
    if k in C:y=C[k]-1
    elif z<-1998 and fold<-3:y+=1
    near=[H[(x+a,z+b)] for a,b in D4 if (x+a,z+b) in H]
    if near and k!=(-1469,-1995):y=min(y,min(near)-2)
    h[k]=y
    seam=y-(135+.176*(x+1460)+.24*(z+1991))
    if y>138 and fold>.9 and z>-1998:cap='snow_block'
    elif abs(seam)<.89 and fold<-1:cap='calcite'
    elif y>=136 and (abs(fold)<1.1 or z<-1995):cap='andesite'
    elif y<133 and y>124 and abs(fold)>4:cap='tuff'
    else:cap='stone'
    mat[k]=cap
 for x in range(S[0]-1,S[0]+2):
  for z in range(S[2]-1,S[2]+2):
   assert (x,z) in h and (x,z) not in occupied
   h[x,z]=S[1]-1;mat[x,z]='andesite'
 spalls={-1992:{-1464:137,-1463:139},
  -1991:{-1464:138,-1463:139},
  -1989:{-1464:139,-1463:142,-1462:140},
  -1988:{-1464:140,-1463:143,-1462:142,-1461:139},
  -1987:{-1464:141,-1463:144,-1462:143,-1461:141},
  -1986:{-1465:138,-1464:141,-1463:141,-1462:140}}
 for z,row in spalls.items():
  for x,Y in row.items():
   if (x,z) in C or (x,z) not in h:
    continue
   h[x,z]=max(h[x,z],Y);mat[x,z]='calcite' if x==-1463 and z<-1987 else 'andesite'
 assert C.keys()<=h.keys(), set(C)-set(h)
 new={}
 for (x,z),y in h.items():
  for Y in range(min(110,y-14),y+1):
   strata=Y-(132+.14*(x+1460)+.21*(z+1990))
   m=mat[x,z] if Y==y else 'tuff' if abs(strata)<.8 and Y>y-10 else 'andesite' if Y>y-5 else 'stone'
   new[x,Y,z]='minecraft:'+m
 return h,new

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
    h,new=needle(original,m)
    a=original|new
    watch=(-1458,137,-1990)
    require(len(h)==571 and len(new)==14335 and not(new.keys()&original.keys()),'Unexpected additive native volume')
    p0=browse(original,ROAD);p1=browse(a,ROAD)
    require(len(p0)==1716 and len(p1)==2139 and all(p1.get(p)==k for p,k in p0.items()),'Preexisting native local dry distance changed')
    roots={p for p in new if any((p[0]+i,p[1],p[2]+j) in original for i,j in D4)}
    seen=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1)):
            p=x+i,y+j,z+k
            if p in new and p not in seen:seen.add(p);q.append(p)
    require(len(seen)==len(new),'Unrooted cortical toe')
    oldxz={p[::2] for p in original};links=[]
    for (x,z),Y in h.items():
        for i,j in D4:
            if (x+i,z+j) in oldxz:
                for y2 in range(Y,Y+3):
                    p=(x,Y+1,z);q=(x+i,y2,z+j)
                    if leg(a,p,q):links.append((p,q))
    require(links==[((-1469,137,-1995),E)],'Unexpected old/new dry travel link')
    require(p1[E]==28 and p1[S]==50 and len(walking(a,watch,S))==6,'Native dry habitat legs drift')
    require(all((S[0]+i,S[1]-1,S[2]+j) in a and all((S[0]+i,S[1]+y,S[2]+j) not in a for y in (0,1,2)) for i in (-1,0,1) for j in (-1,0,1)),'Roost support/headroom invalid')
    def hit(p,target,v):
        eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
        return next((k for k in grid_trace(eye,target) if k in v),None)
    q=(S[0]+.5,S[1]+.75,S[2]+.5)
    ret=walking(a,watch,R)
    require(len(ret)==13 and all(hit(p,q,a) is None for p in ret[:4]) and all(hit(p,q,a) for p in ret[4:]),'Retreat terrain screening changed')
    peak=(-1462.5,144.5,-1986.5)
    through=(ROAD,(-1478,126,-1977),(-1487,125,-1988),(-1491,127,-1994))
    require(all(hit(p,peak,original) is None and hit(p,peak,a) in new for p in through),'Peak no longer appears at actual route on matched eye')
    return new,{'parent':PARENT,'oldRegionSHA256':SOURCE,'proposal':'Needlewind Crag · Rufflet F019 L7',
           'actualSignedRoadFeet':ROAD,'oldRimFeet':E,'newSeamFeet':(-1469,137,-1995),
           'refugeFeet':R,'watchFeet':watch,'bedFeet':S,'upperShoulderFeet':J,
           'newColumns':len(h),'newDryBlocks':len(new),'oldLocalDistancesExact':len(p0),
           'newLocalReachableStances':len(p1)-len(p0),'oldNativeGroundContactColumns':sum(any((x+i,z+j) in oldxz for i,j in D4) for x,z in h),
           'firstScreenedRetreatStep':4,'screenedRetreatPath':ret,'matchedRidgeCueFeet':through,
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
            require((x//512,j//512)==(-3,-4),'Nonlocal native region')
            groups.setdefault(x//16%32+32*(j//16%32),{})[(x%16,y,j%16)]=kind
        require(sorted(groups)==PACKETS,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-3*32+i%32,-4*32+i//32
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
        hdr['composition']['needlewindCrag']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Needlewind Crag dry habitat review. No installation or runtime.')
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
