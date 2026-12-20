"""Cinderthread Wash: inactive proposed Moltres Ekans L3 habitat."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from hashlib import sha256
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
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='8d4d75e9d196ea20b61deef5c008a004b082b84d7bda01ee28bf09b0f72e8c2b'
REGION='region/r.-4.1.mca'
BOX=(-1740,804,-1537,946)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
E=(-1606,86,873);ROAD=(-1582,98,877);R=(-1626,84,872);F=(-1632,85,869);W=(-1642,85,874);S=(-1648,84,880);J=(-1667,87,888)
D4=((-1,0),(1,0),(0,-1),(0,1))
LOW=[(-1607,86,873),(-1615,85,873),R,F,W,S,(-1657,83,885),J]
HIGH=[F,(-1641,89,863),(-1650,94,865),(-1663,96,869),(-1673,91,880),J]
def center(rows):
 out={}
 for row in rows:
  for (x,y,z),(X,Y,Z) in zip(row,row[1:]):
   n=abs(X-x)+abs(Z-z)
   for j in range(n+1):
    yy=round(y+(Y-y)*j/n)
    assert out.get((x,z),yy)==yy,((x,z),yy,out.get((x,z)))
    out[x,z]=yy
    if x!=X and (z==Z or j%2==0):x+=(X>x)-(X<x)
    elif z!=Z:z+=(Z>z)-(Z<z)
 return out
def cinder(w,M):
 H={}
 for x,y,z in w:H[x,z]=max(y,H.get((x,z),-255))
 C=center((LOW,HIGH))
 P=((826,-1690,-1654,(112,118,122,123,123)),(838,-1698,-1638,(112,116,117,119,120)),(851,-1703,-1623,(108,112,118,112,102)),(862,-1705,-1609,(105,117,108,94,86)),(874,-1702,-1606,(105,111,95,85,84)),(886,-1696,-1610,(99,103,91,84,85)),(899,-1683,-1614,(94,94,87,82,81)),(913,-1661,-1621,(86,86,81,81,79)),(920,-1654,-1636,(81,82,80,79,78)))
 h={};mat={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   levels=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    k=x,z
    if k in H or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    u=(x-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=levels[j]+r*(levels[j+1]-levels[j])
    # A broad interrupted lava flow creates a trough with coarse fronts.
    runnel=z-883-.19*(x+1650)+2.7*math.sin((x+1658)*.13)
    bank+=2.25*math.sin(x*.099-z*.075)+1.32*math.cos((z+x*.57)*.13)
    bank-=4.25*math.exp(-(runnel/5.2)**2-((x+1652)/41)**2)
    d,(U,V)=min((math.hypot(x-u,z-v),(u,v)) for u,v in C)
    wt=max(0.,min(1.,(d-1)/7))
    val=round((C[U,V]-1)*(1-wt)+bank*wt)
    if k in C:val=C[k]-1
    else:
     near=[H[(x+a,z+b)] for a,b in D4 if (x+a,z+b) in H]
     if near:val=min(val,min(near)-2)
    h[k]=val
    ridge=abs(val-(91+.15*(x+1660)+.23*(z-867)))<2.2
    if abs(runnel)<3.8 and val<92:cap='tuff'
    elif ridge and x<-1630 and z<891:cap='blackstone'
    elif val>102 or x<-1671 and val>91:cap='basalt'
    elif val<88 and abs(runnel)<6.2 and x<-1618:cap='andesite'
    elif z<854 and x<-1661:cap='smooth_basalt'
    else:cap='tuff' if d<4 or z>894 else 'basalt'
    mat[k]=cap
 for x in range(S[0]-1,S[0]+2):
  for z in range(S[2]-1,S[2]+2):
   assert (x,z) in h and (x,z) not in H
   h[x,z]=S[1]-1;mat[x,z]='tuff'
 rib={
 (-1643,877):88,(-1643,878):89,(-1643,879):88,
 (-1642,876):87,(-1642,877):90,(-1642,878):92,(-1642,879):91,(-1642,880):89,
 (-1641,876):87,(-1641,877):90,(-1641,878):91,(-1641,879):91,(-1641,880):89,
 (-1640,876):87,(-1640,877):88,(-1640,878):90,(-1640,879):89,(-1640,880):88,
 (-1639,877):87,(-1639,878):88,(-1639,879):87}
 assert not(rib.keys()&C.keys())
 for p,v in rib.items():h[p]=max(h[p],v);mat[p]='blackstone' if v%3==0 and p[1]>=878 else 'basalt'
 # Sheltered low catch under the old approach shoulder. It joins
 # the lower fan, not the old campaign by a second walking edge.
 for Z,X,L,Y in ((866,-1607,-1603,82),(867,-1607,-1603,83),(868,-1607,-1604,83),(869,-1606,-1605,83),(870,-1606,-1605,83),(871,-1606,-1606,83)):
  for X0 in range(X,L+1):
   p=X0,Z
   assert p not in H and p not in h
   adj=[H[(X0+i,Z+j)] for i,j in D4 if (X0+i,Z+j) in H]
   h[p]=min(Y,min(adj)-2) if adj else Y;mat[p]='tuff'
 h[-1607,871]=84;mat[-1607,871]='andesite'
 assert C.keys()<=h.keys(), set(C)-set(h)
 new={}
 for (x,z),y in h.items():
  for Y in range(min(66,y-14),y+1):
   m=mat[x,z] if Y==y else ('basalt' if Y>y-4 else 'stone')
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
   for dY in (0,1,-1):
    t=x+i,y+dY,z+j
    if t not in d and leg(w,p,t):d[t]=d[p]+1;q.append(t)
 return d

def verify(w,h,n):
    a=w|n
    H={}
    for x,y,z in w:H[x,z]=max(y,H.get((x,z),-1000))
    links=[]
    for (x,z),Y in h.items():
     for i,j in D4:
      if (x+i,z+j) in H:
       for y2 in range(Y,Y+3):
        m=(x+i,y2,z+j);p=(x,Y+1,z)
        if leg(a,p,m):links.append((p,m))
    contact={p for p in n if any((p[0]+i,p[1],p[2]+j) in w for i,j in D4)}
    visited=set(contact);q=deque(contact)
    while q:
     x,y,z=q.popleft()
     for dx,dy,dz in ((-1,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
      p=x+dx,y+dy,z+dz
      if p in n and p not in visited:visited.add(p);q.append(p)
    require(links==[((-1607,86,873),E)],'Unexpected predecessor travel edge')
    require(len(visited)==len(n)==207636 and len(h)==6343 and not (w.keys()&n.keys()),'Footprint or support drift')
    b=browse(w,ROAD);d=browse(a,ROAD)
    require(len(b)==8833 and len(d)==14970 and all(d.get(p)==q for p,q in b.items()),'One predecessor dry stance changed')
    require(d[S]==79 and d[E]==30,'Exact road-to-hunt segment changed')
    ret=walking(a,W,R)
    def hit(p):
        return next((q for q in grid_trace((p[0]+.5,p[1]+1.62,p[2]+.5),(S[0]+.5,S[1]+.60,S[2]+.5)) if q in a),None)
    require(len(ret)==19 and hit(W) is None and all(hit(p) for p in ret[2:]),'Screened retreat changed')
    require(len(walking(a,W,S))==13 and len(walking(a,(-1606,84,871),E))==5,'Dry watch leg or volcanic landing return changed')
    require(all((S[0]+i,S[1]-1,S[2]+j) in a and all((S[0]+i,S[1]+k,S[2]+j) not in a for k in (0,1,2)) for i in (-1,0,1) for j in (-1,0,1)),'Habitat bed is not nine support and 27 clear')
    return {'parent':PARENT,'oldRegionSHA256':SOURCE,'proposal':'Cinderthread Wash · Ekans F070 L3',
            'oldRouteFeet':ROAD,'oldRimFeet':E,'newSeamFeet':(-1607,86,873),
            'watchFeet':W,'refugeFeet':R,'bedFeet':S,'oldLocalDistancesExact':len(b),
            'newLocalDryStances':len(d)-len(b),'addedDryVoxels':len(n),'newColumns':len(h),
            'retreatPath':ret,'firstScreenedRetreatEdge':next(i for i,p in enumerate(ret) if hit(p)),
            'oldRouteToBed':79,'visualApproval':False,'runtimeEnabled':False}

def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['moltres']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact inherited region bytes changed')
        w=load((z,),BOX)[1][z]
        h,new=cinder(w,m)
        p=verify(w,h,new)
        base=records(raw);revised=dict(base);groups={}
        for (x,y,j),kind in new.items():
            require((x//512,j//512)==(-4,1),'Nonlocal native region')
            groups.setdefault(x//16%32+32*(j//16%32),{})[(x%16,y,j%16)]=kind
        require(len(groups)==37,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-4*32+i%32,1*32+i//32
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
        hdr['composition']['cinderthreadWash']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Cinderthread Wash dry habitat review. No installation or runtime.')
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
