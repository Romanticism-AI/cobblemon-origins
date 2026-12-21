"""Exact final Stormlee altar architectural re-authoring, OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres')]
from stormlee_rainweir import load,records,payload,decode,coords,rebuild,encode,zip_item,OPTS
from stormlee_weather_feather import exact_walk,ALTAR,EXIT
from stormlee_raincrown import WINGS
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import first_hit
PARENT='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
CANDIDATE='c53ef707f93c69e7185ab0488cc176d77491b340c5d82151f0e8b4d143a62543'
CODEC='445802282f46fab3930a481799600d980c634e248491ec991e25fe7e9409ba08'
SOURCE='4928e0b6f9a634801cab2c0c3ed9c6e614710404893bc575a7a812b16fa0a6a1'
REGION='region/r.1.0.mca'
HOME=(672,79,290); EYE=(672.5,80.62,290.5)
SERVICES=((666,79,290),(677,79,289),(678,79,301),(672,76,320),(672,78,336))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
# Face rows physically read as open wings, hooked head and forked tail.
# Face is behind every original four signed altar rays. The weather
# screen is now arranged as one shallow bas-relief rather than isolated
# blocks hanging from a full-depth roof.
ROWS={
86:'C.......CYC.....C',
85:'YC.....CYYC....CY',
84:'.YYC..CYCCYC..YY.',
83:'..CYYYCC.CCYYYC..',
82:'....CYC...CYC....',
81:'.................',
}
PALETTE={'C':'copper_block','Y':'yellow_terracotta'}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def mat(s):return 'minecraft:'+s
def design(old):
 out=dict(old); tags={}
 def put(p,k,t):
  x,y,z=p
  need(660<=x<=684 and 79<=y<=94 and 272<=z<=297,'out of local altar architecture')
  need(p not in ALTAR,'signed altar witness changed')
  out[p]=mat(k);tags[p]=t
 def remove(p,t):
  if p in out:
   need(p not in ALTAR,'signed altar witness removed')
   del out[p];tags[p]=t
 # Existing forward roof was deeply shaded and clipped the actual bird.
 # Retract only its central overhang, preserve paired side canopies.
 for p,k in old.items():
  x,y,z=p
  if 666<=x<=678 and 85<=y<=88 and 280<=z<=284 and k in {mat('spruce_planks'),mat('dark_oak_planks'),mat('copper_block')}:
   remove(p,'central open sky court')
 # One old copper cap is left isolated by the central roof opening.
 remove((679,87,284),'central open sky court')
 # Open the central covered promenade to the weather, retaining a
 # narrow sheltered west aisle and the existing southern service court.
 # The exact old roof was below the long eye ray. This is one continuous
 # architectural opening, not an additional decorative glyph.
 for p,k in old.items():
  x,y,z=p
  if 666<=x<=679 and 85<=y<=89 and 285<=z<=296 and k in {mat('spruce_planks'),mat('dark_oak_planks'),mat('copper_block')}:
   remove(p,'open central processional sky')
 # Reuse all six old east timber supports as an actual narrow
 # sheltered processional gallery. Their old long transverse canopy
 # is replaced by a tapered longitudinal eave, with a dressed stone
 # drip edge and copper weather gutter. No unsupported posts remain.
 for z in range(283,296):
  left=677 if z<=286 else 676 if z<=290 else 675
  for x in range(left,left+4):
   # Preserve the court level route beneath the shallow roof, whose
   # two long timber tie beams meet every old occupied support top.
   put((x,85,z),'dark_oak_planks' if x in (left,left+2) else 'spruce_planks','east gallery tie beam')
   put((x,86,z),'copper_block' if x==left+3 else 'polished_tuff' if x==left else 'tuff_bricks','east gallery roof and gutter')
 # A single tall masonry wind arch on the old bank and boundary footing
 # defines arrival from the south. Open inner span, stepped shoulders,
 # paired dressed stone piers and copper weather band. No floor added.
 for z in (293,294):
  for x in (661,662,683):
   native_top=max((Y for X,Y,Z in old if X==x and Z==z),default=78)
   # Existing occupied structure only; no column crosses an old foot.
   need(native_top>=80,'wind arch lacks original side footing')
   for y in range(native_top+1,94):
    put((x,y,z),'polished_tuff' if y in (84,88,89) else 'tuff_bricks','raised side pier')
  for x in range(663,683):
   d=min(x-662,683-x)
   low=89+min(3,(d+1)//2)
   for y in range(low,94):
    put((x,y,z),'copper_block' if y==93 and z==294 else 'tuff_bricks' if y>low else 'polished_tuff','high open wind arch')
 # Remove scattered hanging color blocks; reused copper wings become
 # continuous on the rear sculpted screen.
 for x,y,z,k in WINGS:
  p=x,y,z
  if old.get(p)==mat(k):remove(p,'remove detached prior decorative tint')
 # Shallow, physically linked screen attached at old side wall shoulders.
 for x in range(664,681):
  for y in (83,84,85,86):
   if y==86 and x in (664,665,679,680):continue
   put((x,y,275),'polished_tuff' if y==86 else 'tuff_bricks','storm tablet backing')
 # One-cell basal strut connects each wing to existing stone. Face
 # occupies over old pedestal headroom, not front altar rays.
 for y,row in ROWS.items():
  need(len(row)==17,'invalid hand-laid bird row')
  for i,c in enumerate(row):
   if c=='.':continue
   x=664+i
   put((x,y,276),PALETTE[c],'laid copper and ochre wing')
   if y<=82 and (x,y,275) not in out:put((x,y,275),'polished_tuff','feather foot support')
 # Crown and sharply angled beak bridge the two wings above the
 # original pedestal silhouette. Dark cut stone at the head/eye gives
 # a deliberate outline instead of anonymous gold lines. Backing is
 # stepped upward only under the bird, framing an open sky aperture.
 for x,y,k in ((670,87,'polished_tuff'),(671,87,'polished_tuff'),(672,87,'polished_tuff'),(673,87,'polished_tuff'),(674,87,'polished_tuff'),
               (671,88,'polished_tuff'),(672,88,'polished_tuff'),(673,88,'polished_tuff'),
               (671,89,'polished_tuff'),(672,89,'polished_tuff')):
  put((x,y,275),k,'stepped crown backing')
 for x,y,k in ((670,86,'copper_block'),(671,86,'yellow_terracotta'),(672,86,'copper_block'),(673,86,'yellow_terracotta'),
               (671,87,'yellow_terracotta'),(672,87,'blackstone'),(673,87,'yellow_terracotta'),(674,87,'copper_block'),
               (671,88,'copper_block'),(672,88,'yellow_terracotta'),(673,88,'yellow_terracotta'),
               (671,89,'yellow_terracotta'),(672,89,'copper_block')):
  put((x,y,276),k,'hand-laid crown eye beak')
 # Existing generic central altar face becomes cut-stone plinth;
 # original copper, cyan strip and all four signed datums untouched.
 for x in range(670,675):
  for y in (79,81,82,83):
   p=x,y,278
   if p not in ALTAR and out.get(p)==mat('smooth_basalt'):
    put(p,'polished_tuff' if y in (79,83) else 'tuff_bricks','dressed altar pedestal')
 # Side canopy eaves receive limited dark/copper material hierarchy,
 # not a uniform plank ceiling or new blockage.
 for p,k in list(out.items()):
  x,y,z=p
  if 662<=x<=682 and 85<=y<=88 and 280<=z<=284 and x not in range(666,679) and k==mat('spruce_planks'):
   put(p,'dark_oak_planks' if z in (280,284) else 'spruce_planks','retained canopy beam')
 edits={p for p in old.keys()|out.keys() if old.get(p)!=out.get(p)}
 add=out.keys()-old.keys(); removed=old.keys()-out.keys(); changed=edits-add-removed
 # Rooted added architecture; no floating new copper.
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old.keys()-removed for d in D6)}
 q=deque(roots);seen=set(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add,'unrooted added sculpture '+str(sorted(add-seen)[:12]))
 # Verify both all new and all retained local roof blocks are grounded
 # by occupied-face chain down to the old y78 court slab.
 def ungrounded(w):
  scope={p for p in w if 657<=p[0]<=690 and 268<=p[2]<=299}
  reached={p for p in scope if p[1]<=78};q=deque(reached)
  while q:
   p=q.popleft()
   for d in D6:
    t=tuple(a+b for a,b in zip(p,d))
    if t in scope and t not in reached:reached.add(t);q.append(t)
  return scope-reached
 need(not ungrounded(out),'ungrounded retained or added roof blocks '+str(sorted(ungrounded(out))[:12]))
 before=exact_walk(old);after=exact_walk(out)
 # None of the removed roof/decorative cells is within a cardinal,
 # diagonal, or overhead two-block interaction envelope of any old
 # reachable standing stance, including the elevated altar route.
 need(not any((x+dx,h,z+dz) in removed for x,y,z in before for dx,dz in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(0,0)) for h in range(y-2,y+3)),'removed roof cell within a reachable stance envelope')
 need(before==after,'court topology changed '+str([(p,a,after.get(p)) for p,a in before.items() if after.get(p)!=a][:12])+' new '+str(sorted(after.keys()-before.keys())[:12]))
 for x in range(670,675):
  for z in range(288,293):
   need(old[x,78,z]==out[x,78,z] and all((x,y,z) not in out for y in range(79,83)),'original spawn pad/clearance changed')
 for aim in ALTAR:
  t=tuple(a+.5 for a in aim)
  need(first_hit(old,EYE,t)==first_hit(out,EYE,t)==aim,'signed altar ray changed '+str(aim))
 for f,t in EXIT:
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5);target=tuple(v+.5 for v in t)
  need(first_hit(old,eye,target)==first_hit(out,eye,target)==t,'signed exit ray changed')
 witness_points={'crown':(671,89,276),'eye':(672,87,276),'beak':(674,87,276),'westWing':(666,84,276),'eastWing':(678,84,276)}
 observations={}
 for name,feet in {'spawn':HOME,'longApproach':(672,79,304)}.items():
  need(feet in before and feet in after,'long approach not native standing')
  eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
  observations[name]={k:first_hit(out,eye,tuple(v+.5 for v in p))==p for k,p in witness_points.items()}
  need(all(observations[name][k] for k in (('crown','beak'))),'bird crown and beak occluded '+str(observations))
 return out,edits,{'birdWitnesses':observations,'oldStances':len(before),'serviceDistances':{str(p):before[p] for p in SERVICES},'newNativeBlocks':len(add),'removedNativeBlocks':len(removed),'materialReplacements':len(changed),'rootContacts':len(roots),'ungroundedRoofBlocks':0,'changedFamilies':dict(Counter(tags[p] for p in edits)),'originalPadProtected':True,'signedAltarRays':4,'signedExitRays':2}
def export(parent,out,codec):
 need(dig(parent.read_bytes())==PARENT,'wrong exact final parent')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact Stormlee region')
  prior=records(raw);old=load(prior);new,edits,review=design(old)
  bins={((x//16)%32)+32*((z//16)%32) for x,y,z in edits};cand=dict(prior)
  for i in sorted(bins):
   cx,cz=coords(i);need(i in prior,'new native packet not intended')
   changed={(x%16,y,z%16):m for (x,y,z),m in new.items() if x//16==cx and z//16==cz}
   n=chunk_nbt(cx,cz,changed,persistent_spruce=True,wetland_plants=True)
   need(parse_chunk(n,cx,cz,**OPTS)==changed,'native packet decode changed')
   cand[i]=encode(n)
  native=rebuild(raw,cand);need(load(records(native))==new,'native exact replay drift')
  receipt=json.loads(base.read('geometry-receipt.json'));row=receipt['regions'][REGION]
  net=len(new)-len(old);row['dry_blocks']+=net;row['sha256']=dig(native);receipt['dry_blocks']+=net
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'nativeClient':False,'visualApproval':False,'installed':False})
  receipt['composition']['stormleeFinalLandmarkV5']=review
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Stormlee final landmark review.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);count=sum(len(decode(i,p)) for i,p in packets.items())
  rec={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':count,'regions':{REGION:{'chunks':len(bins),'dry_blocks':count,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet codec fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact final candidate changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
