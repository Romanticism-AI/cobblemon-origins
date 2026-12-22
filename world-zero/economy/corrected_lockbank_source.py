"""Native-only corrected Lockbank marker proposal, keeping exact legacy 43 providers OFF."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,sys
from corrected_profession_sources import CorrectedSources,PITH,WOODLAND,GEOMETRY,PACKSET,canonical,h,need
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa')]
from stage33_lockbank_native_provider import SOURCE,FACE,build
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload,chunk_key
SCHEMA='origins/corrected-native-lockbank-marker-source/1'
TAG='owln.corrected.lockbank'
class Book:
 def __init__(self,stage,terrain,provider_container):
  self.sources=CorrectedSources(stage,terrain,provider_container)
  with ZipFile(BytesIO(provider_container)) as z:
   legacy=z.read('REVIEW_ONLY/Providers/ORIGINS-Lockbank-Clay-Shared-OFF.zip');need(h(legacy)==SOURCE,'exact old installed marker source remains OFF')
  _,old=build(legacy) # read-only validation of historic three-hit/quality/cadence
  self.terms=old['sourceDirectHitTerms'];self.guards=tuple((xyz,'minecraft:'+name) for xyz,name in FACE);self.center=(1398.13,67,318.5)
  with ZipFile(BytesIO(terrain)) as z:
   meta=json.loads(z.read('geometry-receipt.json'));name='region/r.2.0.mca';region=z.read(name);need(h(region)==meta['regions'][name]['sha256'],'exact corrected raw Lockbank region')
   packets=records(region);cache={}
   for (x,y,zv),mat in self.guards:
    cx,cz=x//16,zv//16;k=(cx,cz)
    if k not in cache:cache[k]=parse_chunk(payload(packets[chunk_key(cx,cz)]),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True)
    need(cache[k].get((x%16,y,zv%16),'minecraft:air')==mat,'exact corrected physical site differs')
  self.identity=h(canonical(dict(schema=SCHEMA,geometry=self.sources.geometry,stage=self.sources.stage,packset=self.sources.packset,legacyProvider=SOURCE,tag=TAG,shape=self.guards,center=self.center,terms=self.terms)))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('terrain',type=Path);p.add_argument('providers',type=Path);a=p.parse_args();b=Book(a.stage,a.terrain.read_bytes(),a.providers.read_bytes());print(json.dumps(dict(stage=a.stage,source=b.identity,guards=len(b.guards),runtime=False),sort_keys=True))
