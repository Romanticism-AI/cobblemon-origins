"""Rooted Emberthorn ash shoulder; restores one missing native landing envelope packet. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife')]
from three_realm_starter_hunt_acreage import read,decode,coords,collision,topmap,D6,D8,OPTS
from dove_gully_native_join import stance_graph,walk
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from offline_anvil import chunk_nbt,parse_chunk
from sparse_world import parse_masks
PARENT='c2cf4ef840e5237a5b2b1c259c78d7635363b51a285a9329c5924042c03203dc'
SOURCE='0242eaaa989fa4af539ec04d5ac0bb7e980255822be949ed01a7a52e140fe166'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-2.1.mca';BOUNDS=(-890,-750,645,725)
ROWS=((702,-782,-779),(703,-784,-778),(704,-785,-778),(705,-787,-780),(706,-789,-782),(707,-790,-785),(708,-790,-787))
BED=(-786,90,697);OBS=(-793,90,697);TIE=(-829,90,685);OLD=(-837,91,687)
MISSING=(-49,44)
def need(v,m):
 if not v:raise ValueError(m)
def dig(b):return sha256(b).hexdigest()
def design(old,mask,beds):
 T=topmap(collision(old));cols={p[::2] for p in old};add={};foot=set();H={}
 for z,lo,hi in ROWS:
  for x in range(lo,hi+1):
   if (x,z) in cols:continue
   need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed Moltres reserve')
   foot.add((x,z));near=[T.get((x+dx,z+dz),-255) for dx,dz in D8]
   y=max(92+int(z in (704,705))+int(x>=-782),max(near)+2);H[x,z]=y
   for Y in range(y-14,y+1):
    k='basalt' if Y<y-4 else 'blackstone' if Y in (y-4,y-2) else 'andesite' if Y==y-1 else 'terracotta'
    if Y==y and x<=-784:k='blackstone'
    add[x,Y,z]=k
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 q=deque(roots);seen=set(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'unrooted physical envelope shoulder')
 n=old|add;o=collision(old);a=collision(n);g0,g1=stance_graph(o),stance_graph(a)
 for f in (TIE,OLD,BED,OBS):
  _,d0=walk(o,g0,f);_,d1=walk(a,g1,f)
  need(d0==d1,'existing acreage dry route changed '+str(f))
 _,d=walk(a,g1,TIE)
 need(not any(p[::2] in foot for p in d),'new shoulder unexpectedly traversable')
 for b in beds:
  x,y,z=b['bed'];f=tuple(b['observer']);eye=(f[0]+.5,f[1]+1.62,f[2]+.5);tar=(x+.5,y+.4,z+.5)
  need(all(n.get((X,y-1,Z))==b['bedSupport'] and all((X,y+i,Z) not in n for i in range(3)) for X in range(x-1,x+2) for Z in range(z-1,z+2)),'old bed guard changed')
  need(first_hit(old,eye,tar)==first_hit(n,eye,tar) is None,'old exact observer ray changed')
  for key in ('retreatA','retreatB'):
   need(all(tuple(p) in d for p in b[key]),'old retreat stance changed')
 return add,{'newNativeColumns':len(foot),'newNativeBlocks':len(add),'rootContacts':len(roots),'oldStancesExact':len(d),'newStances':0,'oldFourBedGuardsAndRaysExact':True,'oldFourRetreatPairsExact':True,'missingEnvelopeChunk':MISSING,'nativeClient':False,'visualApproval':False,'installed':False}
def export(parent,mask,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK,'wrong exact combined parent/mask')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact combined Emberthorn region')
  rec=json.loads(base.read('geometry-receipt.json'));beds=rec['composition']['sanctuaryPriorComposition']['threeRealmStarterHuntAcreage']['moltres']['beds']
  prior=records(raw);old=read(REGION,raw,BOUNDS)
  oldidx=MISSING[0]%32+32*(MISSING[1]%32);need(oldidx not in prior,'missing packet already present')
  m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,r=design(old,m,beds)
  bins={}
  for (x,y,z),k in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]='minecraft:'+k
  cand=dict(prior)
  for i,delta in sorted(bins.items()):
   p=decode(REGION,i,prior[i]) if i in prior else {};need(not p.keys()&delta.keys(),'existing native material replaced')
   n=chunk_nbt(*coords(REGION,i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True)
   need(parse_chunk(n,*coords(REGION,i),**OPTS)==p|delta,'native codec drift');cand[i]=encode(n)
  need(set(cand)-set(prior)=={oldidx},'unexpected native packet count')
  native=rebuild(raw,cand);need(read(REGION,native,BOUNDS)==old|add,'native exact replay drift')
  row=rec['regions'][REGION];row['dry_blocks']+=len(add);row['chunks']+=1;row['sha256']=dig(native);rec['dry_blocks']+=len(add);rec['terrain_chunks']+=1
  r.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':1,'authoredMaterialCounts':dict(Counter(add.values()))})
  rec['composition']['emberthornSoutheastEnvelope']=r
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF rooted Emberthorn native envelope.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(REGION,i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**r}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
