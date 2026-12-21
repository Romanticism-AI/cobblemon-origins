"""Stormlee V4 rooted west windbreak and rain weathering, exact V3 review. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import sin,cos
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife')]
from stormlee_rainweir import load,records,decode,coords,rebuild,encode,zip_item,OPTS
from stormlee_weather_feather import exact_walk,ALTAR,EXIT
from sparse_world import parse_masks
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import first_hit
PARENT='bf3098f07afcc9bbb907220af7b1f77bb073725096a6c1583677c28da2b02b4c'
SOURCE='6df2d0a99909053e69da6ad13c1ac94bd6749044365fe68fb964a1fb3180be98'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.1.0.mca'
HOME=(672,79,290);EYE=(672.5,80.62,290.5)
SERVICES=((666,79,290),(677,79,289),(678,79,301),(672,76,320),(672,78,336))
FOCI=((652,104,263),(691,105,262),(675,99,268),(681,100,267),(671,108,263))
OBS=((671,79,292),(670,79,296),(666,82,351))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
# Actual unoccupied southern rim of the old windward rock.
# Each row deliberately follows the real old native cutoff with
# a small irregular addition; no giant rectangular terrain.
A=((342,640,642),(343,641,645),(344,643,647),(345,646,650),(346,649,654),(347,653,658),(348,656,659),(349,658,660))
B=((337,633,635),(338,632,635),(339,632,636),(340,633,637),(341,635,639),(342,638,639),(343,640,640))
def need(v,m):
 if not v:raise ValueError(m)
def dig(v):return sha256(v).hexdigest()
def mat(s):return 'minecraft:'+s
def design(old,mask):
 top={}
 for x,y,z in old:top[x,z]=max(y,top.get((x,z),-255))
 out=dict(old);tags={}
 def put(p,k,t,replace=False):
  x,y,z=p
  need(631<=x<=667 and 72<=y<=106 and 325<=z<=353,'outside exact context scope '+str(p))
  need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside old signed Zapdos reserve')
  if p in old and not replace:return
  out[p]=mat(k);tags[p]=t
 # Moss/ash soil belongs to old leeward high shoulders and rain
 # deposition pockets, never the sanctuary route or service ground.
 # Patch boundaries are coherent hand-sited ellipses along contour and
 # a dry mineral runnel separates them instead of per-cell random noise.
 patches=((642,332,10,6),(651,336,9,6),(645,342,9,6),(658,345,7,5))
 natural={mat(k) for k in ('tuff','andesite','clay','basalt','smooth_basalt')}
 for (x,z),y in top.items():
  if not (631<=x<=665 and 327<=z<=352 and 79<=y<=90):continue
  p=(x,y,z)
  if old[p] not in natural:continue
  near=[top.get((x+dx,z+dz),y-4) for dx,dz in D8]
  rise=max(abs(y-Y) for Y in near)
  cover=min(((x-X)/rx)**2+((z-Z)/rz)**2 for X,Z,rx,rz in patches)
  dry_run=abs(x-(644+.67*(z-327)))<=1.4
  # Exposed blade ridge remains mineral, gently sloping wet lee
  # shelves gain dark green moss. Never modify the protected old route
  # east x>=666, old top support still a full dry cube.
  if cover<=1.10 and rise<=2 and not dry_run:
   put(p,'moss_block','connected leeward moss soil',True)
  elif dry_run and old[p] in {mat('tuff'),mat('clay')}:
   put(p,'andesite' if y>=82 else 'clay','dry exposed runoff seam',True)
 # Mineral bands in old exposed western terrace faces: undercut
 # dark basalt seam follows geological level, tuff cap above.
 for p,k in old.items():
  x,y,z=p
  if not(637<=x<=664 and 78<=y<=87 and 328<=z<=350) or k not in natural|{mat('stone')} or (x,z) not in top or y>=top[x,z]:continue
  if (x+1,y,z) in old and (x,y,z+1) in old:continue
  if (x,y+1,z) not in old:continue
  seam=81+round((z-336)*.105)
  if y==seam:put(p,'smooth_basalt','exposed dark mineral band',True)
  elif y in (seam-1,seam+1) and k!=mat('clay'):put(p,'andesite','rain-cut mineral shoulder',True)
 # Build narrow raised erosion shoulders only in previously empty
 # columns. Entire old solid volume remains untouched. Existing old
 # highest walkable crest cannot step onto these elevated wild roots.
 H={};newcols=set()
 for profile in (A,B):
  for z,lo,hi in profile:
   for x in range(lo,hi+1):
    if (x,z) in top:continue
    n=[Y for (X,Z),Y in top.items() if abs(X-x)<=5 and abs(Z-z)<=5]
    need(bool(n),'new roots far from native bank '+str((x,z)))
    near=[top.get((x+dx,z+dz),-255) for dx,dz in D8]
    # Contiguous cliff crest, height tied to actual nearby old face.
    y=max(max(n)+1,max(near)+2,90+int(profile is A))
    H[x,z]=y;newcols.add((x,z))
    for q in range(max(73,y-15),y+1):
     k='moss_block' if q==y else 'tuff' if q>=y-3 else 'andesite' if q==y-4 else 'basalt'
     if q==y-2 and (x+z)%5==0:k='andesite'
     put((x,q,z),k,'irregular raised native windbreak rooting shoulder')
 # Exact tree root columns, chosen by the real old cutoff, not by map
 # coordinates in a generic tree generator. Two trunks lean toward
 # the same sheltered direction, unequal heights and branch bends.
 def tree(root,levels,branches,clumps,name):
  x,z=root;need(root in H,'tree not in new erosion shoulder '+str(root));base=H[root]
  last=(x,base,z)
  for dx,dy,dz in levels:
   p=x+dx,base+dy,z+dz
   # Connect explicit bent paths by Manhattan timber, all physically
   # grounded. Vertical rise first, then horizontal lean.
   u=list(last)
   for j in (1,0,2):
    while u[j]!=p[j]:
     u[j]+=1 if u[j]<p[j] else -1
     put(tuple(u),'spruce_log',name+' bent trunk')
   last=p
  for a,b in branches:
   u=[x+a[0],base+a[1],z+a[2]];p=(x+b[0],base+b[1],z+b[2])
   for j in (0,2,1):
    while u[j]!=p[j]:
     u[j]+=1 if u[j]<p[j] else -1
     put(tuple(u),'spruce_log',name+' asymmetric branch')
  for dx,dy,dz,rx,rz,ry in clumps:
   for X in range(-rx,rx+1):
    for Z in range(-rz,rz+1):
     for Y in range(-ry,ry+1):
      if (X/(rx+.5))**2+(Z/(rz+.5))**2+(Y/(ry+.5))**2>1:continue
      p=x+dx+X,base+dy+Y,z+dz+Z
      if out.get(p)==mat('spruce_log'):continue
      put(p,'spruce_leaves',name+' asymmetric rain-swept crown')
  # Exposed root pairs follow the added windbreak shoulder only.
  for dx,dz in ((-1,0),(0,-1),(1,0),(2,0)):
   X,Z=x+dx,z+dz
   if (X,Z) in H:
    p=X,H[X,Z]+1,Z
    if abs(H[X,Z]-base)<=1:put(p,'spruce_log',name+' visible root flare')
  return base
 a=tree((647,345),[(0,1,0),(0,2,0),(1,3,0),(1,4,1),(2,5,1),(2,6,1),(3,7,1)],
      [((1,3,0),(-1,4,-1)),((1,4,1),(4,4,2)),((2,5,1),(0,6,2)),((2,6,1),(4,7,1))],
      [(-1,5,-1,2,1,1),(3,5,2,3,2,1),(0,6,2,2,2,1),(4,7,1,2,2,1),(3,8,1,1,1,1)],'western tall windbreak')
 b=tree((635,339),[(0,1,0),(0,2,0),(1,3,0),(1,4,1),(2,5,1)],
      [((1,3,0),(-1,3,-1)),((1,4,1),(3,4,1))],
      [(-1,4,-1,2,1,1),(3,4,1,2,2,1),(2,5,1,2,2,1),(2,6,1,1,1,1)],'lower lee windbreak')
 edits={p for p in old.keys()|out.keys() if old.get(p)!=out.get(p)}
 add=out.keys()-old.keys();need(old.keys()<=out.keys(),'old material removed')
 new_roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 q=deque(new_roots);seen=set(new_roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add,'ungrounded new weather context '+str(sorted(add-seen)[:30]))
 before=exact_walk(old);after=exact_walk(out)
 need(before==after,'existing native collision graph changed '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:12])+' new '+str(sorted(after.keys()-before.keys())[:12]))
 # None of the old actual stance body clearances are now occupied;
 # old terrain position/material support remains a solid full cube.
 need(all((x,y,z) not in out and (x,y+1,z) not in out for x,y,z in before),'old reachable standing volume changed')
 for t in ALTAR:need(first_hit(old,EYE,tuple(a+.5 for a in t))==first_hit(out,EYE,tuple(a+.5 for a in t))==t,'old signed altar ray changed')
 for f,t in EXIT:
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5);need(first_hit(old,eye,tuple(a+.5 for a in t))==first_hit(out,eye,tuple(a+.5 for a in t))==t,'old exit ray changed')
 for f in OBS:
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
  need(all(first_hit(old,eye,tuple(a+.5 for a in t))==first_hit(out,eye,tuple(a+.5 for a in t))==t for t in FOCI),'new landscape obscures stormbird from exact arrival '+str(f))
 return out,edits,{'newNativeBlocks':len(add),'materialReplacements':len(edits)-len(add),'newRootColumns':len(newcols),'rootContacts':len(new_roots),'oldStances':len(before),'newStances':0,'oldCollisionVolumesExact':True,'oldServiceDistances':{str(p):before[p] for p in SERVICES},'signedAltarRays':4,'signedExitRays':2,'preservedStormbirdRays':15,'treeFootingY':[a,b],'treeRoots':[(647,a,345),(635,b,339)],'treeCrownHeightAboveFooting':[9,7],'authoredFamilies':dict(Counter(tags[p] for p in edits))}
def export(parent,mask,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK,'wrong exact V3/mask')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact V3 Stormlee region')
  prior=records(raw);old=load(prior);m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos'];new,edits,review=design(old,m)
  bins={((x//16)%32)+32*((z//16)%32) for x,y,z in edits};cand=dict(prior)
  for i in sorted(bins):
   cx,cz=coords(i);changed={(x%16,y,z%16):v for (x,y,z),v in new.items() if x//16==cx and z//16==cz}
   n=chunk_nbt(cx,cz,changed,persistent_spruce=True,wetland_plants=True)
   need(parse_chunk(n,cx,cz,**OPTS)==changed,'native decode drift');cand[i]=encode(n)
  native=rebuild(raw,cand);need(load(records(native))==new,'native replay drift')
  rec=json.loads(base.read('geometry-receipt.json'));r=rec['regions'][REGION];net=len(new)-len(old);cn=len(cand)-len(prior)
  r['dry_blocks']+=net;r['sha256']=dig(native);r['chunks']+=cn;rec['dry_blocks']+=net;rec['terrain_chunks']+=cn
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':cn,'nativeClient':False,'visualApproval':False,'installed':False})
  rec['composition']['stormleeStormbirdContextV4']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF stormbird V4 weather context.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);count=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':count,'regions':{REGION:{'chunks':len(bins),'dry_blocks':count,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
