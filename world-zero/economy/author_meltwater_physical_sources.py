"""OFF direct 9d39 wet source proposal; exact five tuff replacement cells, nine dry rim."""
from argparse import ArgumentParser
from collections import defaultdict
from itertools import product
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
import json,zlib
from offline_anvil import parse_chunk,chunk_nbt,SECTOR,MELTWATER_SOURCES
from galespine_lee_spall import records,payload,chunk_key
from audit_frostpine_meltwater import BOWL,STANCES,NEIGHBORS
from author_stormfern_physical_hosts import h,need
BASE='9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a'
NAME='region/r.-3.-1.mca'
def decode(raw,cx,cz,wet=False):
 return parse_chunk(raw,cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=wet)
def build(raw):
 need(h(raw)==BASE and BOWL==MELTWATER_SOURCES,'exact candidate and reviewed water cells required')
 with ZipFile(BytesIO(raw)) as z:
  m=json.loads(z.read('geometry-receipt.json'));regions={n:z.read(n) for n in m['regions']}
 need(all(h(v)==m['regions'][n]['sha256'] for n,v in regions.items()),'source native region integrity')
 rim={(x+a,y,z+b) for x,y,z in BOWL for a,b in NEIGHBORS}-BOWL
 need(len(rim)==9,'reviewed closed rim changed')
 old=regions[NAME];packets=records(old);out=dict(packets);cache={}
 def at(p):
  x,y,z=p;cx,cz=x//16,z//16;k=(cx,cz)
  if k not in cache:cache[k]=decode(payload(packets[chunk_key(cx,cz)]),cx,cz)
  return cache[k].get((x%16,y,z%16),'minecraft:air')
 checks=[(p,'minecraft:tuff') for p in BOWL|rim]+[((x,y-1,z),'minecraft:stone') for x,y,z in BOWL]+[((x,y+i,z),'minecraft:air') for x,y,z in BOWL|rim for i in (1,2)]+[((x,y+i,z),'minecraft:air') for x,y,z in STANCES for i in (0,1,2)]
 need(all(at(p)==v for p,v in checks),'actual closed hydrology or dry bank witness changed')
 by=defaultdict(dict);touched=[]
 for x,y,z in BOWL:by[x//16,z//16][x%16,y,z%16]='minecraft:water'
 for (cx,cz),delta in by.items():
  i=chunk_key(cx,cz);src=payload(packets[i]);prior=decode(src,cx,cz)
  need(all(prior.get(p)=='minecraft:tuff' for p in delta),'water replacement must be exact reviewed tuff')
  need(any(src==chunk_nbt(cx,cz,prior,persistent_spruce=p,wetland_plants=w,cook_plants=c,commercial_shelf=True,stormfern_hosts=True) for p,w,c in product((False,True),repeat=3)),'prior native metadata not reproducible')
  dst=chunk_nbt(cx,cz,prior|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=True)
  need(decode(dst,cx,cz,True)==prior|delta,'native wet readback differs')
  blob=zlib.compress(dst,9);p=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;out[i]=p+bytes(-len(p)%SECTOR)
  touched.append(dict(chunk=[cx,cz],oldExact=len(prior)-len(delta),tuffToWater=len(delta),before=h(src),after=h(dst)))
 header=bytearray(SECTOR);contents=[];sector=2
 for i,p in sorted(out.items()):
  n=len(p)//SECTOR;need(0<n<256,'invalid chunk sector span');header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;contents.append(p)
 new=bytes(header)+old[SECTOR:2*SECTOR]+b''.join(contents);need(records(new)==out,'native wet region table mismatch');regions[NAME]=new
 # Keep total volume metadata explicit, water is not dry. Existing all-dry region metrics cannot be interpreted as wet occupied count.
 entry=m['regions'][NAME];entry.update(sha256=h(new),dry_blocks=entry['dry_blocks']-5,source_water=5);m['dry_blocks']-=5;m['source_water']=5
 m['composition']['meltwaterPhysicalSources']={'parent':BASE,'water':sorted(BOWL),'rim':sorted(rim),'bank':sorted(STANCES),'tuffReplaced':5,'otherOccupiedChanges':0,'runtimeActivated':False,'hydrologyVisualApproved':False}
 result=BytesIO()
 with ZipFile(result,'w') as z:
  def put(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
  for k,v in sorted(regions.items()):put(k,v)
  put('geometry-receipt.json',json.dumps(m,sort_keys=True).encode());put('README.txt',b'OFF wet Meltwater source geometry. Not dry archive, no fishing payout or activation.')
 return result.getvalue(),dict(base=BASE,archive=h(result.getvalue()),region=NAME,oldRegion=h(old),newRegion=h(new),water=5,rim=9,witnesses=len(checks),touched=touched,dryBlocks=m['dry_blocks'],oldOtherChanges=0,runtimeActivated=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','out','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();raw,proof=build(a.base.read_bytes())
 with a.out.open('xb') as f:f.write(raw)
 with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True)
 print(json.dumps(proof,sort_keys=True))
