"""Stormlee sculpted Stormbird monument, exact commercial-shelf review. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife')]
from stormlee_rainweir import load,records,payload,decode,coords,rebuild,encode,zip_item,OPTS
from stormlee_weather_feather import exact_walk,ALTAR,EXIT
from stormlee_raincrown import WINGS
from sparse_world import parse_masks
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import first_hit
PARENT='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
SOURCE='1ceb4123cdc3f199a30c55bcfb20c1f1124e36e42bdef57f86631d9e595ced37'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.1.0.mca'
HOME=(672,79,290); EYE=(672.5,80.62,290.5)
SERVICES=((666,79,290),(677,79,289),(678,79,301),(672,76,320),(672,78,336))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(0,0))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def mat(s):return 'minecraft:'+s
def inside(x,y,poly):
 hit=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:hit=not hit
 return hit
# Wing silhouettes are independently hand laid, leading shoulder edge,
# joint, single long outer ray, bifurcated primary tips; not a pixel glyph.
# The physical feather volume sweeps behind the breast at each wing joint.
WEST_POLY=[(668,96),(664,97),(659,101),(655,102),(650,107),(652,100),(647,99),(654,96),(651,93),(659,94),(657,89),(666,92),(670,91)]
EAST_POLY=[(676,96),(681,98),(686,101),(692,106),(691,100),(698,101),(694,96),(689,95),(694,92),(685,94),(687,89),(679,92),(674,91)]
def design(old,mask):
 out=dict(old);tags={}
 def put(p,k,t,replace=False):
  x,y,z=p
  need(646<=x<=699 and 72<=y<=109 and 251<=z<=298,'out of sanctuary monument bounds '+str(p))
  need(p not in ALTAR,'signed altar witness changed')
  need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed Zapdos reserve')
  if p in old and not replace:return
  out[p]=mat(k);tags[p]=t
 def remove(p,t):
  if p in out:
   need(p not in ALTAR,'signed altar witness removed')
   del out[p];tags[p]=t
 # Open a single central processional sightline while keeping the old
 # paired side supports and rebuilding a purposeful eastern rain gutter.
 for p,k in old.items():
  x,y,z=p
  if ((666<=x<=678 and 85<=y<=88 and 280<=z<=284) or (666<=x<=679 and 85<=y<=89 and 285<=z<=296)) and k in {mat('spruce_planks'),mat('dark_oak_planks'),mat('copper_block')}:
   remove(p,'central open sky procession')
 remove((679,87,284),'central open sky procession')
 for p,k in old.items():
  x,y,z=p
  # Remove old inner projection of western eave, plus the exposed
  # cross-beam tips at the actual longer arrival. Retain the old wall
  # canopy roots at x≤662 and the southern stable structure.
  if ((663<=x<=665 and 85<=y<=88 and 280<=z<=296) or (664<=x<=672 and 85<=y<=87 and 297<=z<=298)) and k in {mat('spruce_planks'),mat('dark_oak_planks'),mat('copper_block')}:
   remove(p,'retracted old cantilevered inner roof edge')
 for z in range(283,296):
  left=677 if z<=286 else 676 if z<=290 else 675
  for x in range(left,left+4):
   put((x,85,z),'dark_oak_planks' if x in (left,left+2) else 'spruce_planks','rain gallery timber tie',True)
   put((x,86,z),'copper_block' if x==left+3 else 'polished_tuff' if x==left else 'tuff_bricks','rain gallery cover and gutter',True)
 for x,y,z,k in WINGS:
  p=x,y,z
  if old.get(p)==mat(k):remove(p,'prior detached relief removal')
 # The weather collector is a tiered, faceted, cut-stone foundation on
 # existing northern rain slope. The construction widens nearest the
 # ancient storm rock and narrows toward the stone perch.
 # Ground only on old columns or immediate stepped hard stone extension.
 for z in range(257,269):
  for x in range(663,682):
   d=abs(x-672)+max(0,abs(z-263)-2)
   if d>9:continue
   H=84 if d>=7 else 86 if d>=5 else 88 if d>=3 else 89
   for y in range(72,H+1):
    k='basalt' if y<80 else 'tuff_bricks' if y<H else 'polished_tuff'
    if y==H and d in (5,7):k='copper_block' if x in (668,676) else 'polished_tuff'
    if y>=82 and d>=7 and z in (266,267) and x in (666,678):k='blackstone'
    put((x,y,z),k,'rooted faceted rain collector')
 # Copper conductors emerge from the two lower collector shoulders
 # toward the twin talons, in narrow grounded bands with a weathered
 # facing. These are decorative dry rain channels, not live fluid.
 for side in (-1,1):
  for t in range(5):
   x=672+side*(7-t);z=265; y=84+min(t,3)
   put((x,y,z),'copper_block','collector conductor',True)
   if t<4:put((x,y,z+1),'polished_tuff','stone gutter edge',True)
 # Two independently shaped feet and bent talons, body overlaps
 # their upper ankles. Front-facing toe tips are dark cut stone.
 for sign in (-1,1):
  x=672+2*sign
  for y in range(89,94):
   for z in (263,264):put((x,y,z),'yellow_terracotta' if y>=92 else 'copper_block','bent talon and ankle')
  for q in (-1,0,1):
   for z in (265,266):
    put((x+q,89,z),'blackstone' if z==266 else 'copper_block','three talon claw tips')
 # Real volumetric breast: layer body polygon sections by height.
 # Multiple front/back cross-sections build full silhouette, depth,
 # belly shade and two shoulders blending into wing roots.
 BODY={91:(2,2),92:(3,3),93:(4,3),94:(4,4),95:(5,4),96:(5,3),97:(4,3),98:(3,3),99:(2,2)}
 for y,(rx,rz) in BODY.items():
  for x in range(672-rx,673+rx):
   for z in range(263-rz,264+rz):
    if ((x-672)/rx)**2+((z-263)/rz)**2>1.18:continue
    k='yellow_terracotta' if z>=263 else 'copper_block'
    if y<=93 and z>=264:k='blackstone'
    if z>=265 and y>=94 and abs(x-672)<=1:k='yellow_terracotta'
    put((x,y,z),k,'sculpted deep breast and shoulders')
 # Wing volumes sweep north/back, shoulder thickness 3–4 and blade
 # tips one. Leading feather faces use ochre, lower flight feathers
 # and central separator use weathered dark stone/copper.
 for sign,poly in ((-1,WEST_POLY),(1,EAST_POLY)):
  for x in range(min(t[0] for t in poly),max(t[0] for t in poly)+1):
   for y in range(89,108):
    if not inside(x+.5,y+.5,poly):continue
    d=abs(x-672);front=265-min(3,d//7)+int(sign==1 and d>14)
    depth=3 if d<10 else 2 if d<17 else 1
    for z in range(front-depth+1,front+1):
     k='yellow_terracotta' if z==front else 'copper_block'
     if d>6 and y <= 92+(d-6)//6:k='blackstone'
     elif d>9 and y <= 94+(d-9)//7:k='copper_block'
     if d>16 and y>=100 and z<front:k='blackstone'
     put((x,y,z),k,'swept angular western primaries' if sign<0 else 'swept angular eastern primaries')
 # Swept triangular tail feathers behind the body, anchored via a
 # compact dark tail root and tapering tips in separate planes.
 for i in range(7):
  z=260-i;y=93-i//2
  for dx in range(-min(3,i//2+1),min(3,i//2+1)+1):
   if i>4 and dx==0:continue
   put((672+dx,y,z),'blackstone' if dx==0 or i>4 else 'copper_block','split trailing tail')
 # Angular raptor profile on a narrow long neck, turned east.
 # A single visible horizontal dark eye stripe under strong brow,
 # long tapered hooked bill; no paired frontal round "cute" eyes.
 HEAD={97:(671,674,263,266),98:(672,675,263,266),
       99:(672,676,263,267),100:(671,677,263,267),
       101:(671,676,263,266),102:(671,674,262,265)}
 for y,(lo,hi,za,zb) in HEAD.items():
  for x in range(lo,hi+1):
   for z in range(za,zb+1):
    if x in (lo,hi) and z in (za,zb) and y not in (99,100):continue
    k='yellow_terracotta' if z>=264 else 'copper_block'
    if y==99 and x>=674 and z==267:k='blackstone'
    put((x,y,z),k,'angular turned raptor head')
 # Deliberately one front eye (not two black squares): broad ochre
 # brow above angular dark stripe, no stubby symmetrical snout.
 for x in range(674,677):
  put((x,100,268),'yellow_terracotta','strong upper raptor brow')
 for x in (675,676):
  put((x,99,268),'blackstone','deep lateral eye stripe')
 # Long, tapered side profile and downward hook.
 for x in range(677,684):
  for z in (266,267):
   if x<=681:
    put((x,100,z),'copper_block','long angular upper bill')
   if x>=681 or x==677:
    put((x,99,z),'copper_block','tapered hooked bill')
 for p in ((682,98,267),(683,98,267),(683,97,267)):
  put(p,'blackstone','dark downward bill tip')
 # Single jagged crown with rear-leaning secondary spikes.
 for x,y,z in ((671,102,264),(670,103,264),(669,104,264),(668,105,264),(667,106,264),
               (671,103,265),(671,104,265),(670,105,265),(670,106,265),(669,107,265),
               (673,102,264),(673,103,264),(672,104,264),(672,105,264)):
  put((x,y,z),'yellow_terracotta','rear swept jagged crown')
 # Add only explicit core bridges at wing/body joins if the swept
 # shoulder receded away from the breast; all volumes attach by faces.
 for x in range(667,678):
  for z in (263,264):
   put((x,95,z),'copper_block','continuous shoulder spar')
 # Dress the old altar retaining face, not its signed copper/cyan
 # reliquary or any standing support floor; broad color hierarchy
 # tied to the sculpted collector, original collision preserved.
 for p,k in old.items():
  x,y,z=p
  if 665<=x<=680 and 80<=y<=84 and 275<=z<=278 and p not in ALTAR and k in {mat('tuff'),mat('smooth_basalt'),mat('andesite')}:
   if (x in (666,679) and y>=81) or (y==84 and x not in (671,672)):
    put(p,'polished_tuff','cut-stone frame on old altar retaining face',True)
   elif z in (275,276) and (x in (667,678) or y==83):
    put(p,'tuff_bricks','coherent old altar ashlar course',True)
 edits={p for p in old.keys()|out.keys() if old.get(p)!=out.get(p)}
 add=out.keys()-old.keys();removed=old.keys()-out.keys()
 retained=old.keys()-removed;roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in retained for d in D6)}
 q=deque(roots);seen=set(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 # Diagonal feather points are intentional but solid sculpture
 # must join by occupied faces, not invisible diagonal support.
 # Bridge only gaps ≤3 within the actual sculpted feather volume.
 import itertools
 pending=set(add-seen);bridges=0
 while pending:
  near=None
  for p in sorted(pending):
   if p[1]<89 or p[2]>271:continue
   for d in (2,3):
    for dx in range(-d,d+1):
     for dy in range(-d,d+1):
      for dz in range(-d,d+1):
       if abs(dx)+abs(dy)+abs(dz)!=d:continue
       t=p[0]+dx,p[1]+dy,p[2]+dz
       if t in seen:
        near=(p,t);break
      if near:break
     if near:break
    if near:break
   if near:break
  need(near is not None,'unrooted remote sculpt feature '+str(sorted(pending)[:20]))
  p,t=near;u=list(p)
  for i in (2,1,0):
   while u[i]!=t[i]:
    u[i]+=1 if u[i]<t[i] else -1
    v=tuple(u)
    if v==t:continue
    if v not in out:
     put(v,'copper_block','short face-connected sculpted feather joint');bridges+=1;seen.add(v);add=out.keys()-old.keys()
  q=deque([near[0]]);seen.add(near[0])
  while q:
   v=q.popleft()
   for d in D6:
    t=tuple(a+b for a,b in zip(v,d))
    if t in add and t not in seen:seen.add(t);q.append(t)
  pending=set(add-seen)
 need(bridges<=90,'excessive geometric joint filler')
 edits={p for p in old.keys()|out.keys() if old.get(p)!=out.get(p)}
 need(seen==add,'unrooted new monument coordinates '+str(sorted(add-seen)[:50]))
 before=exact_walk(old);after=exact_walk(out)
 need(before==after,'old sanctuary topology changed '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:12])+' new '+str(sorted(after.keys()-before.keys())[:16]))
 need(not any((x+dx,h,z+dz) in removed for x,y,z in before for dx,dz in D8 for h in range(y-2,y+3)),'removed old roof within prior reachable envelope')
 for x in range(670,675):
  for z in range(288,293):
   need(old[x,78,z]==out[x,78,z] and all((x,y,z) not in out for y in range(79,83)),'old pad changed')
 for t in ALTAR:
  need(first_hit(old,EYE,tuple(q+.5 for q in t))==first_hit(out,EYE,tuple(q+.5 for q in t))==t,'old altar ray changed')
 for f,t in EXIT:
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
  need(first_hit(old,eye,tuple(q+.5 for q in t))==first_hit(out,eye,tuple(q+.5 for q in t))==t,'old exit ray changed')
 # Ground retained old roof structures as well; no floating old material.
 scope={p for p in out if 646<=p[0]<=699 and 251<=p[2]<=299}
 reached={p for p in scope if p[1]<=78};q=deque(reached)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in scope and t not in reached:reached.add(t);q.append(t)
 need(not scope-reached,'ungrounded retained architecture '+str(sorted(scope-reached)[:30]))
 focal={'westWing':(657,100,263),'eastWing':(687,100,264),'beak':(683,98,267),'eye':(675,99,268),'crown':(669,107,265)}
 obs={}
 for name,f in {'spawn':HOME,'approach':(672,79,304)}.items():
  need(f in before,'unsigned eye stance')
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
  obs[name]={k:{'at':p,'visible':p in out and first_hit(out,eye,tuple(q+.5 for q in p))==p} for k,p in focal.items()}
 return out,edits,{'newNativeBlocks':len(add),'removedNativeBlocks':len(removed),'materialReplacements':len(edits)-len(add)-len(removed),'rootContacts':len(roots),'oldStances':len(before),'serviceDistances':{str(p):before[p] for p in SERVICES},'signedAltarRays':4,'signedExitRays':2,'protectedSpawn':True,'newStances':0,'observations':obs,'authoredFamilies':dict(Counter(tags[p] for p in edits)),'ungroundedRoofBlocks':0}
def export(parent,mask,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK,'wrong exact parent/mask')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact commercial-shelf Stormlee region')
  prior=records(raw);old=load(prior);m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos'];new,edits,review=design(old,m)
  bins={((x//16)%32)+32*((z//16)%32) for x,y,z in edits};cand=dict(prior)
  for i in sorted(bins):
   cx,cz=coords(i); changed={(x%16,y,z%16):v for (x,y,z),v in new.items() if x//16==cx and z//16==cz}
   n=chunk_nbt(cx,cz,changed,persistent_spruce=True,wetland_plants=True)
   need(parse_chunk(n,cx,cz,**OPTS)==changed,'packet decode drift');cand[i]=encode(n)
  native=rebuild(raw,cand);need(load(records(native))==new,'native replay drift')
  rec=json.loads(base.read('geometry-receipt.json'));row=rec['regions'][REGION];net=len(new)-len(old);cn=len(cand)-len(prior)
  row['dry_blocks']+=net;row['sha256']=dig(native);row['chunks']+=cn;rec['dry_blocks']+=net;rec['terrain_chunks']+=cn
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':cn,'nativeClient':False,'visualApproval':False,'installed':False})
  rec['composition']['stormleeStormbirdMonumentV2']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Stormlee sculpted Stormbird monument.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);count=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':count,'regions':{REGION:{'chunks':len(bins),'dry_blocks':count,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
