"""Exact saved Stage33 edible-bed geometry; report absence without fake placement."""
from stage33_food_nodes import sites,h,GEOMETRY
from pathlib import Path
from zipfile import ZipFile
from argparse import ArgumentParser
from collections import defaultdict
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','economy','continental','platform','qa','zapdos')]
from iceglass_moraine_sill import records,payload,chunk_key
from offline_anvil import parse_chunk
def verify(path):
 raw=Path(path).read_bytes()
 if h(raw)!=GEOMETRY:raise ValueError('exact signed Stage33 geometry required')
 chunks=defaultdict(set);positions={}
 for k,s in sites().items():
  x,y,z=s.host;a,b,c=s.stand
  p=[s.host,(x,y-1,z),s.stand,(a,b-1,c),(a,b+1,c),(a,b+2,c),(x,y-2,z)]
  positions[k]=p
  for px,_,pz in p:chunks[px//512,pz//512].add((px//16,pz//16))
 vox={}
 with ZipFile(path) as z:
  for (rx,rz),cs in sorted(chunks.items()):
   packets=records(z.read(f'region/r.{rx}.{rz}.mca'))
   for cx,cz in sorted(cs):
    for (x,y,zz),mat in parse_chunk(payload(packets[chunk_key(cx,cz)]),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=True,extra_dry={'moss_block'}).items():vox[cx*16+x,y,cz*16+zz]=mat
 details={};ready=[];hold=[]
 for k,p in positions.items():
  s=sites()[k];got=[vox.get(v,'minecraft:air') for v in p]
  expected=['minecraft:brown_mushroom' if s.realm==3 else 'minecraft:fern','minecraft:podzol' if s.realm==3 else 'minecraft:moss_block']
  if got[2]!='minecraft:air' or got[4:6]!=['minecraft:air']*2 or got[3]=='minecraft:air':raise ValueError('signed edible stand or support changed')
  if got[:2]==expected:ready.append(k)
  elif s.realm==1 and got[:2]==['minecraft:air']*2:hold.append(k)
  else:raise ValueError('unexpected physical edible site disagreement')
  details[k]={'realm':s.realm,'cells':[[list(a),b] for a,b in zip(p,got)],'expectedPlants':expected,'nativeShapePresent':k in ready}
 if (len(ready),len(hold))!=(7,2):raise ValueError('exact Stage33 edible site distribution changed')
 return dict(schema='origins/stage33-food-node-geometry/1',geometry=GEOMETRY,physicallyPresent=ready,missingPith=hold,details=details,allStandCellsPreserved=True,nativeActivation=False,clientObserved=False)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('geometry');a=p.parse_args();print(json.dumps(verify(a.geometry),sort_keys=True))
