"""Corrected exact nine edible physical sites; no old provider activation."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys,json
from corrected_profession_sources import CorrectedSources,GEOMETRY,PACKSET,canonical,h,need
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa')]
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload,chunk_key
SCHEMA='origins/corrected-food-physical-source/1'
class Book:
 def __init__(self,stage,terrain,providers):
  self.sources=CorrectedSources(stage,terrain,providers);self.sites=self.sources.food.sites;self.guards={}
  with ZipFile(BytesIO(terrain)) as z:
   meta=json.loads(z.read('geometry-receipt.json'));regions={};cache={}
   for k,s in self.sites.items():
    x,y,zv=s.host;a,b,c=s.stand;g=[(x,y,zv,'minecraft:brown_mushroom' if s.realm==3 else 'minecraft:fern'),(x,y-1,zv,'minecraft:podzol' if s.realm==3 else 'minecraft:moss_block'),*((a,b+j,c,'minecraft:air') for j in range(3))]
    for xx,yy,zz,mat in g:
     cx,cz=xx//16,zz//16;name=f'region/r.{cx//32}.{cz//32}.mca';chunk=(cx,cz)
     if name not in regions:
      raw=z.read(name);need(h(raw)==meta['regions'][name]['sha256'],'signed corrected edible region');regions[name]=records(raw)
     if chunk not in cache:cache[chunk]=parse_chunk(payload(regions[name][chunk_key(*chunk)]),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=(cx,cz)==(-81,-28))
     need(cache[chunk].get((xx%16,yy,zz%16),'minecraft:air')==mat,f'corrected edible guard differs {k,xx,yy,zz,mat}')
    self.guards[k]=g
  self.identity=h(canonical(dict(schema=SCHEMA,stage=self.sources.stage,geometry=self.sources.geometry,packset=self.sources.packset,guards=self.guards)))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('terrain',type=Path);p.add_argument('providers',type=Path);a=p.parse_args();b=Book(a.stage,a.terrain.read_bytes(),a.providers.read_bytes());print(json.dumps(dict(stage=a.stage,source=b.identity,guards=sum(map(len,b.guards.values())),sites=len(b.sites),runtime=False),sort_keys=True))
