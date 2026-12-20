"""Underdeveloped Moltres haul flank: broad connected volcanic runout, revision V2, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque,Counter
from hashlib import sha256
from math import sin,cos,exp,hypot
import gzip,json,sys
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
SOURCE='1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f'
REGION='region/r.-4.3.mca'
BOX=(-2032,1720,-1710,1960)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
D4=((-1,0),(1,0),(0,-1),(0,1)); E=(-1857,107,1817); R=(-1855,99,1807)
C0=(-1857,107,1818);V=(-1854,97,1836);F=(-1850,88,1857);G=(-1845,84,1879);J=(-1833,91,1911);K=(-1808,104,1900)
TRAIL=(C0,(-1857,106,1820),(-1858,105,1824),(-1857,101,1830),V,(-1851,93,1845),F,(-1853,85,1868),G,(-1840,88,1894),J,(-1827,96,1904),K)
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
def profile(w,M):
 H={}
 for x,y,z in w:
  if w[x,y,z] not in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}:H[x,z]=max(y,H.get((x,z),-255))
 occupied={p[::2] for p in w}
 C=center(TRAIL)
 P=((1810,-1928,-1828,(101,107,106,103,101)),(1820,-1962,-1766,(103,104,108,104,100)),
 (1834,-1974,-1749,(114,110,100,101,110)),(1850,-1977,-1744,(114,103,90,96,118)),
 (1868,-1973,-1742,(113,100,83,89,116)),(1886,-1958,-1749,(116,102,82,94,112)),
 (1904,-1940,-1770,(111,102,84,93,109)),(1923,-1921,-1790,(104,99,91,94,101)),
 (1940,-1895,-1819,(100,96,90,94,98)),(1949,-1877,-1840,(96,92,91,96,95)))
 h={};shade={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   levels=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    p=x,z
    if p in occupied or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    u=(x-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=levels[j]+r*(levels[j+1]-levels[j])
    runoff=x+1851-.26*(z-1870)-5.1*sin((z-1845)*.091)
    shelf=x+1784+.35*(z-1871)
    bank+=2.15*sin(x*.085-z*.102)+1.04*cos((z+x*.49)*.147)
    bank-=5.4*exp(-(runoff/8.5)**2-((z-1875)/51)**2)
    bank-=3.1*exp(-(shelf/6.2)**2-((z-1874)/31)**2)
    if -1885<x<-1800 and 1817<z<1923:
     d,(U,V0)=min((hypot(x-u,z-v),(u,v)) for u,v in C)
     wt=max(0.,min(1.,(d-1.75)/10.))
     y=round((C[U,V0]-1)*(1-wt)+bank*wt)
    else:y=round(bank)
    if z<1833 and abs(x+1857)<=22:
     y=min(y,107-round(min(7,(z-1818)*.46))+round(.044*abs(x+1857)))
    if p in C:y=C[p]-1
    near=[H[(x+a,z+b)] for a,b in D4 if (x+a,z+b) in H]
    if near and p!=C0[::2]:y=min(y,min(near)-2)
    h[p]=y;shade[p]=(runoff,shelf)
 assert set(C)<=set(h),set(C)-set(h)
 return h,shade,H

def low(y):
    return min(64,y-18)
def materials(h,shade):
 out={}
 for (x,z),y in h.items():
  run,shelf=shade[x,z];side=abs(run)
  b1=sin(x*.074+z*.103)+.37*cos(x*.166-z*.111)
  slope=sum(abs(y-h.get((x+i,z+j),y)) for i,j in D4)/4
  # Continuous dried ash thalweg, basalt banks exposed on steeper burns.
  if side<2.1 and y<92:cap='tuff'
  elif side<7.5 and slope<1.15 and y<98:cap='terracotta'
  elif 8.5<side<39 and y<102 and x<-1842 and 1839<z<1926 and slope<.92 and sin((x+.71*z)*.077)+.64*cos(z*.156)>.10:cap='terracotta'
  elif 9<side<27 and y<96 and x<-1846 and z>1855 and slope<.95:cap='tuff'
  elif y>103 and (side>52 and b1>-.4 or slope>=1.4):cap='basalt'
  elif abs(y-(100+.105*(x+1859)-.076*(z-1870)))<1.65 and side>17 and slope>.60:cap='smooth_basalt'
  elif abs(shelf)<4.4 and y<=97:cap='tuff'
  elif y<90 and side<14 and b1>.65:cap='yellow_terracotta'
  elif 1.05<slope<=1.35 and y>91:cap='stone'
  else:cap='tuff' if b1>.43 else 'andesite'

  out[x,z]=cap
 return out
def material(x,Y,z,y,cap):
    plane=Y-(96+.12*(x+1854)-.14*(z-1868))
    kind=cap if Y==y else ('tuff' if abs(plane)<.9 and Y>y-11 else 'basalt' if Y>y-4 and cap in ('basalt','smooth_basalt') else 'andesite' if Y>y-4 else 'stone')
    return 'minecraft:'+kind

class Terrain:
    """Foot graph in memory, one compact height map instead of ~833k dict keys."""
    def __init__(self,prior,h):self.prior=prior;self.h=h
    def get(self,p,fallback=None):
        x,y,z=p
        col=self.h.get((x,z))
        if col is not None and low(col)<=y<=col:return 'minecraft:stone'
        return self.prior.get(p,fallback)
    def __contains__(self,p):return self.get(p) is not None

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


def verify(w,h,H):
    a=Terrain(w,h)
    links=[]
    for (x,z),Y in h.items():
        for i,j in D4:
            if (x+i,z+j) not in H:continue
            for Y0 in range(Y,Y+3):
                p=(x,Y+1,z);q=(x+i,Y0,z+j)
                if leg(a,p,q):links.append((p,q))
    require(links==[(C0,E)],'More than one usable old/new seam')
    old=browse(w,R);new=browse(a,R)
    require(len(old)==10877 and len(new)==33789 and all(new.get(p)==k for p,k in old.items()),'Old native dry distance changed')
    pathLengths=tuple(len(walking(a,p,q))-1 for p,q in [(R,E),(E,V),(E,F),(F,G),(G,J),(J,K)])
    require(pathLengths==(12,22,47,27,44,36),'Measured natural slope itinerary changed')
    roots={p for p in h if any((p[0]+i,p[1]+j) in H and any((p[0]+i,Y,p[1]+j) in w for Y in range(low(h[p]),min(H[p[0]+i,p[1]+j],h[p])+1)) for i,j in D4)}
    require(len(roots)==180,'Native volumetric roots changed')
    seen=set(roots);q=deque(roots)
    while q:
        p=q.popleft()
        for i,j in D4:
            n=(p[0]+i,p[1]+j)
            if n in h and n not in seen and max(low(h[p]),low(h[n]))<=min(h[p],h[n]):
                seen.add(n);q.append(n)
    require(len(seen)==len(h)==23027,'Terrain contains detached sections')
    require(sum(y-low(y)+1 for y in h.values())==832462,'Exact volume drift')
    return {'parent':PARENT,'oldRegionSHA256':SOURCE,'newColumns':len(h),'addedDryVoxels':832462,
        'nativeGroundedContactColumns':len(roots),'oldLocalDistancesExact':len(old),'newReachableDryStances':len(new)-len(old),
        'oldRimFeet':E,'newSeamFeet':C0,'oldAuthoredUpperRoadFeet':R,
        'actualLowThroughRoadSample':(-1854,90,1795),'slopeViewFeet':V,'lowerFanFeet':F,
        'runoffFeet':G,'outerValleyFeet':J,'oppositeShoulderFeet':K,'exactDryLegs':pathLengths,
        'visualApproval':False,'runtimeEnabled':False}

def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['moltres']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact old Moltres region changed')
        w=load((z,),BOX)[1][z]
        h,shade,H=profile(w,m)
        p=verify(w,h,H);caps=materials(h,shade)
        p['surfaceMaterials']=dict(Counter(caps.values()))
        base=records(raw);revised=dict(base);groups={}
        for (x,z0),y in h.items():
            require((x//512,z0//512)==(-4,3),'Other region would be affected')
            groups.setdefault(x//16%32+32*(z0//16%32),[]).append((x,z0,y))
        require(len(groups)==114,'Changed packet set drift')
        package_dry=0
        for i,cols in sorted(groups.items()):
            cx,cz=-4*32+i%32,3*32+i//32
            old=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            adds={}
            for x,z0,y in cols:
                for Y in range(low(y),y+1):
                    adds[x%16,Y,z0%16]=material(x,Y,z0,y,caps[x,z0])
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
        row['sha256']=digest(raw2);row['dry_blocks']+=p['addedDryVoxels'];row['chunks']+=diff
        hdr['dry_blocks']+=p['addedDryVoxels'];hdr['terrain_chunks']+=diff
        p.update({'changedPackets':len(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['moltresHaulFlankRunoutV2']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Moltres regional haul flank dry landform review. No installation or runtime.')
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
