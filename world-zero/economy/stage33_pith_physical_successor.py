"""OFF exact four-block Articuno Pith bed placement on neutral-Archive successor.
No stage authority transfer. Independent local D4 portal replacement proof.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict,deque
from hashlib import sha256
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','economy','continental','platform','qa','zapdos','moltres','articuno','wildlife/renewable_population')]
from offline_anvil import chunk_nbt,parse_chunk,MELTWATER_SOURCES
from galespine_lee_spall import records,payload
from stormlee_rainweir import rebuild,encode,zip_item
from verify_leegrass_final_meadow import raw_states
from verify_early_nursery_world_combined import nursery_opts
from verify_broad_corridor_landforms import OFF,PASSABLE,D4,ys
BASE='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f'
REGION='region/r.-3.-1.mca';CX,CZ=-81,-28;PACKET=143
ADD={(-1289,105,-442):'minecraft:moss_block',(-1289,106,-442):'minecraft:fern',(-1286,105,-440):'minecraft:moss_block',(-1286,106,-440):'minecraft:fern'}
STANDS={(-1289,105,-441),(-1287,105,-440)};PROTECTED_LOCAL={(-1295,105,-447)}
def h(raw):return sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def world(p):return p[0]+CX*16,p[1],p[2]+CZ*16
def local(p):return p[0]-CX*16,p[1],p[2]-CZ*16
def read_area(path,bounds):
 xa,xb,za,zb=bounds;out={}
 with ZipFile(path) as z:
  for rx in range(xa//512,xb//512+1):
   for rz in range(za//512,zb//512+1):
    n=f'region/r.{rx}.{rz}.mca'
    if n not in z.namelist():continue
    packets=records(z.read(n))
    for i,p in packets.items():
     cx,cz=rx*32+i%32,rz*32+i//32
     if cx*16+15<xa or cx*16>xb or cz*16+15<za or cz*16>zb:continue
     for (x,y,z),mat in parse_chunk(payload(p),cx,cz,**nursery_opts(cx,cz)).items():
      u,v=cx*16+x,cz*16+z
      if xa<=u<=xb and za<=v<=zb:out[u,y,v]=mat
 return out
def graph(vox,bounds):
 m=defaultdict(int);f=defaultdict(int)
 for (x,y,z),v in vox.items():
  if v not in PASSABLE|{'minecraft:brown_mushroom'}:m[x,z]|=1<<(y+OFF)
  if v=='minecraft:water':f[x,z]|=1<<(y+1+OFF)
 feet={p:(v<<1)&~v&~(v>>1)&~f[p] for p,v in m.items()}
 vertices={(x,y,z) for (x,z),v in feet.items() for y in ys(v)}
 def edges(p):
  x,y,z=p;bit=1<<(y+OFF);solid=m[x,z]
  for dx,dz in D4:
   X,Z=x+dx,z+dz;target=m.get((X,Z),0);a=feet.get((X,Z),0)&(bit|(bit<<1)|(bit>>1))
   if solid&(bit<<2):a&=~(bit<<1)
   if target&(bit<<1):a&=~(bit>>1)
   for Y in ys(a):yield X,Y,Z
 return vertices,edges
def dists(edges,a):
 d={a:0};q=deque([a])
 while q:
  n=q.popleft()
  for p in edges(n):
   if p not in d:d[p]=d[n]+1;q.append(p)
 return d
def local_proof(parent):
 # Entire exterior graph is byte-identical, so equality of all ordered
 # boundary portal distances plus in-area protected goals proves every
 # prior external route and the two stopped fishing-bank routes unchanged.
 bounds=(-1298,-1277,-451,-431);before=read_area(parent,bounds);after=before|ADD
 need(all(p not in before for p in ADD),'Pith target not exact prior air')
 need(all(before.get((x,104,z))=='minecraft:tuff' for x,_,z in ADD if _==105),'Pith bed support differs')
 bv,be=graph(before,bounds);av,ae=graph(after,bounds);xa,xb,za,zb=bounds
 portal=lambda v:{p for p in v if p[0] in (xa,xb) or p[2] in (za,zb)}|STANDS|PROTECTED_LOCAL
 targets=portal(bv);need(targets==portal(av) and (STANDS|PROTECTED_LOCAL)<=bv&av,'prior boundary portal/fishing stance changed')
 changed=[]
 for a in sorted(targets):
  bd,ad=dists(be,a),dists(ae,a)
  for b in targets:
   if bd.get(b)!=ad.get(b):changed.append([a,b,bd.get(b),ad.get(b)])
 return dict(bounds=bounds,priorPortalCount=len(targets),orderedPortalPairs=len(targets)**2,changedPortalDistances=changed,localOldVertices=len(bv),localNewVertices=len(av),removedDryStances=sorted(bv-av),addedDryStances=sorted(av-bv),fishingStands=sorted(STANDS),protectedLocalHabitat=sorted(PROTECTED_LOCAL),allExternalDistancesExactlyPreserved=not changed)
def build(parent,out):
 need(h(parent.read_bytes())==BASE,'exact neutral Archive successor required');proof=local_proof(parent)
 need(proof['allExternalDistancesExactlyPreserved'],'Pith four blocks alter exact boundary route distances')
 with ZipFile(parent) as a:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];raw=a.read(REGION);need(h(raw)==rows[REGION]['sha256'],'source exact Pith region');old=records(raw);p=old[PACKET];opts=nursery_opts(CX,CZ);vox=parse_chunk(payload(p),CX,CZ,**opts);need(all(local(v) not in vox for v in ADD),'Pith prior air expected')
  delta={local(v):m for v,m in ADD.items()};changed=encode(chunk_nbt(CX,CZ,vox|delta,**{k:v for k,v in opts.items() if k!='extra_dry'}));new=dict(old);new[PACKET]=changed;native=rebuild(raw,new)
  need(records(native)==new and all(new[i]==q for i,q in old.items() if i!=PACKET) and native[4096:8192]==raw[4096:8192],'unrelated native packet/header changed')
  oldraw,newraw=raw_states(p),raw_states(changed);need(all(newraw.get(k)==v for k,v in oldraw.items()) and set(newraw)-set(oldraw)==set(delta),'exact four native states differ or old raw cells changed')
  need(all(newraw[k]['Name']==v for k,v in delta.items()),'wrong native Pith state output')
  need(meta['source_water']==228 and rows[REGION]['sha256']==h(raw),'prior water census differs')
  rows[REGION]['sha256']=h(native);rows[REGION]['dry_blocks']+=4;meta['dry_blocks']+=4
  rec=dict(schema='origins/articuno-pith-native-four-block-successor/1',base=BASE,changedRegion=REGION,changedPacket=PACKET,sourceRegion=h(raw),candidateRegion=h(native),allPriorRawStatesInChangedPacket=len(oldraw),fourNativeBlocks=[[list(p),v] for p,v in sorted(ADD.items())],waterSourcesUnchanged=meta['source_water'],nativeChunksUnchanged=meta['terrain_chunks'],localExactRouteProof=proof,runtimeActivated=False,stage33AuthorityRepinned=False,visualApproval=False)
  meta['composition']['articunoPithPhysicalBeds']=rec
  with ZipFile(out,'x') as z:
   for n in sorted(rows):zip_item(z,n,native if n==REGION else a.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Articuno Pith four physical plant blocks; no runtime activation or stage repin.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 a=ArgumentParser();a.add_argument('parent',type=Path);a.add_argument('out',type=Path);q=a.parse_args();print(json.dumps(build(q.parent,q.out),sort_keys=True))
