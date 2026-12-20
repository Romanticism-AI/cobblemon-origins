"""Articuno Moraine approach broad glacial shoulder. Review only."""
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
from zapdos_windfold_grove import tree
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='3c4232c6556f35e41096f9fed4dac397efaa8cff067be8719dc7c179a52e2bd0'
REGION='region/r.-4.-2.mca'
BOX=(-1830,-674,-1554,-519)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
D4=((-1,0),(1,0),(0,-1),(0,1))
E=(-1610,95,-606);W=(-1756,97,-614);N0=(-1610,95,-605);S0=(-1756,97,-613)
R=(-1657,98,-607)
P=((N0),(-1610,98,-595),(-1620,101,-583),(-1642,106,-571),(-1664,104,-566),(-1682,99,-562),(-1697,101,-562),(-1720,106,-564),(-1740,103,-576),(-1752,98,-595),S0)
SECTIONS=((-1790,-638,-591,(92,91,97,95,88)),(-1766,-631,-549,(95,98,103,110,105)),(-1737,-633,-528,(98,101,104,118,116)),(-1707,-637,-521,(97,95,100,109,112)),(-1675,-633,-521,(97,89,97,106,109)),(-1643,-628,-525,(95,92,103,115,117)),(-1616,-621,-541,(96,100,109,112,108)),(-1597,-615,-563,(95,91,101,103,103)),(-1582,-611,-588,(94,94,98,96,94)))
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
 occupied={p[::2] for p in w};C=center(P);h={};shade={}
 for A,B in zip(SECTIONS,SECTIONS[1:]):
  for x in range(A[0],B[0]+(B==SECTIONS[-1])):
   t=(x-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   ys=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for z in range(lo,hi+1):
    p=x,z
    if p in occupied or not M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
    u=(z-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=ys[j]+r*(ys[j+1]-ys[j])
    scour=x+1684+.27*(z+587)+4.5*sin((z+605)*.082)
    rib=x+1725-.46*(z+563)-3.0*sin((z+543)*.13)
    slot=x+1627-.26*(z+581)+2.7*sin((z+573)*.089)
    bank+=2.2*sin(x*.079-z*.084)+1.4*cos(z*.112+x*.042)
    bank-=8.6*exp(-(scour/6.4)**2-((z+594)/27)**2)
    bank-=7.9*exp(-((scour-.25)/2.35)**2)*min(1.,max(0.,(-z-580.)/8.0))
    bank-=3.5*exp(-(slot/10.2)**2-((z+580)/28)**2)
    bank+=5.5*exp(-(rib/7.9)**2-((z+552)/26)**2)
    d,(X,Z)=min((hypot(x-u,z-v),(u,v)) for u,v in C)
    wt=min(1,max(0,(d-1.9)/10))
    y=round((1-wt)*(C[X,Z]-1)+wt*bank)
    # Continuous dry recovery line along the glacial runoff bed. Its
    # narrow floor is deep below both banks and exits onto the far fan.
    if abs(scour)<2.7 and -613<=z<=-573:
     ramp=(76+max(0,round((z+604)*.20))) if z<=-589 else (79+z+588)
     y=ramp
    if p in C:y=C[p]-1
    near=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
    if near and p not in (N0[::2],S0[::2]):y=min(y,min(near)-2)
    h[p]=y;shade[p]=(scour,rib,slot,d)
 roots={p for p in h if any((p[0]+i,p[1]+j) in H and any((p[0]+i,Y,p[1]+j) in w for Y in range(low(h[p]),min(H[p[0]+i,p[1]+j],h[p])+1)) for i,j in D4)}
 seen=set(roots);front=deque(roots)
 while front:
  p=front.popleft()
  for i,j in D4:
   n=p[0]+i,p[1]+j
   if n in h and n not in seen and max(low(h[p]),low(h[n]))<=min(h[p],h[n]):seen.add(n);front.append(n)
 h={p:y for p,y in h.items() if p in seen};shade={p:y for p,y in shade.items() if p in seen}
 require(set(C)<=h.keys(),str(set(C)-h.keys()))
 return h,shade,H
def low(y):
 return min(68,y-18)
def materials(h,shade):
 out={}
 for (x,z),y in h.items():
  scour,rib,slot,d=shade[x,z]
  slope=sum(abs(y-h.get((x+i,z+j),y)) for i,j in D4)/4
  pack=y-(106+.072*(x+1692)-.067*(z+563)+1.2*sin((z+566)*.137))
  if abs(scour)<2 and y<92 and slope<1.4:cap='packed_ice'
  elif d<2.1:cap='tuff' if z<-576 else 'andesite'
  elif pack>1.1 and (slope<1.12 or y>112):cap='snow_block'
  elif abs(rib)<4 and slope>=1.4:cap='andesite'
  elif slope>=1.22 or abs(scour)<6.9:cap='andesite' if abs(pack)>3 else 'stone'
  elif d>5 and 0.31<pack<1.2 and z>-586 and slope<.90:cap='snow_block'
  elif abs(slot)<5 and y>=93 and slope<1.:cap='tuff'
  else:cap='andesite' if y>100 else 'tuff'
  out[x,z]=cap
 return out
def material(x,Y,z,y,cap):
 if cap=='packed_ice' and Y>y-2:return 'minecraft:packed_ice'
 if Y==y:return 'minecraft:'+cap
 if Y>y-4:return 'minecraft:'+('andesite' if y>=100 else 'tuff')
 return 'minecraft:stone'
# Sparse wind-screened spruce groups on retained moraine benches, with
# gravel flood / ice occupying lower runout and snowline above the trees.
TREE_GROUPS=((-1736,-594,8,3,1,1,4,'flag'),(-1728,-594,6,2,-1,1,3,'tall'),
             (-1730,-600,7,3,1,1,3,'fork'),(-1632,-590,8,3,-1,1,4,'flag'),
             (-1640,-586,7,2,0,1,4,'tall'),(-1648,-594,6,2,1,1,3,'flag'))
def decorate(h,shade):
 assert all(p[:2] in h for p in TREE_GROUPS)
 plan={};priorities={}
 closed={p for p,(_,_,_,d) in shade.items() if d<=5}
 def emit(x,Y,z,kind,rank):
  p=x,Y,z; t=x,z
  if t not in h or t in closed or Y<=h[t]:return False
  if rank>=priorities.get(p,-1):plan[p]='minecraft:'+kind;priorities[p]=rank
  return True
 for item in TREE_GROUPS:
  x,z,*_=item
  require(max(abs(h[x+i,z+j]-h[x,z]) for i,j in D4)<=2,'Spruce unrooted')
  tree(h,item,emit,closed)
 root={(x,h[x,z]+1,z) for x,z,*_ in TREE_GROUPS}
 six=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
 # Trim non-rooted sprigs clipped by the native slopes.
 seen=set(root);q=deque(root)
 while q:
  x,Y,z=q.popleft()
  for a,b,c in six:
   p=x+a,Y+b,z+c
   if p in plan and p not in seen:seen.add(p);q.append(p)
 require(root<=plan.keys(),'Missing spruce anchor')
 return {p:m for p,m in plan.items() if p in seen}

class Terrain:
    """Foot graph in memory, one compact height map instead of ~833k dict keys."""
    def __init__(self,prior,h,decor):self.prior=prior;self.h=h;self.decor=decor
    def get(self,p,fallback=None):
        x,y,z=p
        col=self.h.get((x,z))
        if col is not None and low(col)<=y<=col:return 'minecraft:stone'
        return self.decor.get(p,self.prior.get(p,fallback))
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



def verify(w,h,H,decor):
 a=Terrain(w,h,decor);links=[]
 for (x,z),Y in h.items():
  for i,j in D4:
   if (x+i,z+j) not in H:continue
   for yy in range(Y,Y+3):
    p=x,Y+1,z;q=x+i,yy,z+j
    if leg(a,p,q):links.append((p,q))
 require(sorted(links)==sorted(((N0,E),(S0,W))),str(links))
 old=browse(w,R);new=browse(a,R)
 prior=len(walking(w,E,W))-1
 later=len(walking(a,E,W))-1
 internal=len(walking(a,N0,S0,forbidden=set(H)))-1
 print('old/new/inland',prior,later,internal,'stances',len(old),len(new),'delta',sum(new.get(p)!=k for p,k in old.items()),flush=True)
 require(prior==later==174 and internal+2>=prior,'New place shortcuts existing native route')
 require(all(new.get(p)==k for p,k in old.items()),'Old native dry distance changed')
 roots={p for p in h if any((p[0]+i,p[1]+j) in H and any((p[0]+i,Y,p[1]+j) in w for Y in range(low(h[p]),min(H[p[0]+i,p[1]+j],h[p])+1)) for i,j in D4)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for i,j in D4:
   n=p[0]+i,p[1]+j
   if n in h and n not in seen and max(low(h[p]),low(h[n]))<=min(h[p],h[n]):
    seen.add(n);q.append(n)
 require(len(seen)==len(h),'Detached terrain')
 feet=[(x,y+1,z) for (x,z),y in h.items() if -1710<=x<=-1660 and -619<=z<=-580]
 lowest=min(feet,key=lambda p:p[1])
 require(lowest in new,'Low incision has no dry recovery')
 recovery=len(walking(a,lowest,P[len(P)//2]))-1
 low_feet={p for p in feet if p[1]<83}
 require(low_feet and low_feet<=new.keys(),'A deeper glacial floor point has no exit')
 center=P[len(P)//2]
 return {'parent':PARENT,'oldRegionSHA256':SOURCE,'newColumns':len(h),'addedDryVoxels':sum(y-low(y)+1 for y in h.values())+len(decor),'scrubVoxels':dict(Counter(decor.values())),
  'nativeGroundedContactColumns':len(roots),'oldLocalDistancesExact':len(old),'newReachableDryStances':len(new)-len(old),
  'eastOldRim':E,'westOldRim':W,'newDryTies':links,'oldDryLength':prior,'alternateDryLength':internal+2,
  'throughShoulderCenter':center,'lowIncisionFeet':lowest,'lowIncisionDryRecoverySteps':recovery,'lowIncisionFloorStancesSafe':len(low_feet),'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact old Articuno region changed')
        w=load((z,),BOX)[1][z]
        h,shade,H=profile(w,m)
        decor=decorate(h,shade)
        p=verify(w,h,H,decor);caps=materials(h,shade)
        p['surfaceMaterials']=dict(Counter(caps.values()))
        base=records(raw);revised=dict(base);groups={}
        for (x,z0),y in h.items():
            require((x//512,z0//512)==(-4,-2),'Other region would be affected')
            groups.setdefault(x//16%32+32*(z0//16%32),[]).append((x,z0,y))
        require(len(groups)>20,'Too few affected terrain packets')
        package_dry=0
        for i,cols in sorted(groups.items()):
            cx,cz=-4*32+i%32,-2*32+i//32
            old=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            adds={}
            for x,z0,y in cols:
                for Y in range(low(y),y+1):
                    adds[x%16,Y,z0%16]=material(x,Y,z0,y,caps[x,z0])
            for (x,Y,z0),kind in decor.items():
                if (x//16,z0//16)==(cx,cz):
                    require((x%16,Y,z0%16) not in adds,'Spruce collides with ground')
                    adds[x%16,Y,z0%16]=kind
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
        hdr['composition']['articunoGlacialShoulder']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Articuno glacial shoulder dry landform review. No installation or runtime.')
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
