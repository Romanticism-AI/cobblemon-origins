"""Corrected exact nine initial shared gathering sites (three per realm).
Legacy provider packs never armed; native candidate geometry read and source audit.
"""
from corrected_starter_acquisition import Book as IssueBook,REALM,MATS,h,canonical,need
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from dataclasses import dataclass,asdict
import json,sys
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa')]
from offline_anvil import NBT,decode_words
from galespine_lee_spall import records,payload,chunk_key
SCHEMA='origins/corrected-starter-harvest-source/1'
NATIVE='d2cec94dc312a0750f695fa4d57343a0220aaa96b5895781ca37861bf81b77cc'
PROVIDERS={1:'ORIGINS-Canonical-Frostpine-OFF.zip',2:'ORIGINS-Canonical-Stormfern-OFF.zip',3:'ORIGINS-Canonical-Blackglass-Copper-OFF.zip'}
@dataclass(frozen=True)
class Site:
 key:str;realm:int;center:tuple;stand:tuple;radius:float;guards:tuple;source:str;renew:int;award:int
class Book:
 def __init__(self,stage,terrain,providers):
  self.issue=IssueBook(stage,terrain,providers);self.sources=self.issue.sources
  with ZipFile(BytesIO(providers)) as z:
   raw=z.read('REVIEW_ONLY/Providers/ORIGINS-Native-Gather-Markers-OFF.zip');need(h(raw)==NATIVE,'exact native old marker source OFF')
   with ZipFile(BytesIO(raw)) as f:data=json.loads(f.read('origins-native-gather-marker.json'))
   need(not data['active'] and not data['mutationAuthority'] and not data['hostMounted'],'exact source marker remains OFF')
   self.sites={}
   for name,v in data['sites'].items():
    r=v['realm'];stand=v['stance'];self.sites[name]=Site(name,r,tuple(map(float,v['marker'])),tuple(map(float,stand[:3])),float(stand[3]),tuple(tuple(a) for a in v['states']),v['source'],600 if r==1 else 700,6 if r==1 else 7)
   storm=z.read('REVIEW_ONLY/Providers/'+PROVIDERS[2]);with_source=h(storm)
   with ZipFile(BytesIO(storm)) as f:
    meta=json.loads(f.read('origins-canonical-stormfern-proof.json'));host=json.loads(f.read('origins-physical-stormfern-provider.json'));need(not host['active'] and host['dynamicPlacement'] is False and len(meta['nodes'])==3,'exact authored physical Stormfern hosts')
    for v in meta['nodes']:
     x,y,zv=v['feet'];a,b,c=v['host'];key='stormfern_'+v['id'];cx=x+.5+(a-x)*.32;cz=zv+.5+(c-zv)*.32
     states=((a,b,c,'minecraft:fern'),(a,b-1,c,'minecraft:dirt'),(x,y-1,zv,'minecraft:'+v['floor']),*((x,y+j,zv,'minecraft:air') for j in range(3)))
     self.sites[key]=Site(key,2,(cx,float(y),cz),(x+.5,float(y),zv+.5),.85,states,with_source,500,5)
   need(len(self.sites)==9 and [sum(v.realm==r for v in self.sites.values()) for r in (1,2,3)]==[3,3,3],'exact nine initial source beds')
   for r,n in PROVIDERS.items():
    raw=z.read('REVIEW_ONLY/Providers/'+n)
    with ZipFile(BytesIO(raw)) as f:
     p=json.loads(f.read('origins-gathering-profession-levels.json'));need((p['experiencePerSuccess'],p['respawnTicks'],p['cap'])==({1:6,2:5,3:7}[r],{1:600,2:500,3:700}[r],10) and p['startsOff'] and not p['classXP'],'exact paid source profession XP/cap')
  with ZipFile(BytesIO(terrain)) as z:
   meta=json.loads(z.read('geometry-receipt.json'));regions={};cache={}
   for name,v in self.sites.items():
    for x,y,zv,mat in v.guards:
     cx,cz=x//16,zv//16;file=f'region/r.{cx//32}.{cz//32}.mca';k=(cx,cz)
     if file not in regions:
      raw=z.read(file);need(h(raw)==meta['regions'][file]['sha256'],'signed source region');regions[file]=records(raw)
     if k not in cache:
      stream=NBT(payload(regions[file][chunk_key(*k)]));chunk=stream.root();need(not stream.s.read(1) and (chunk['DataVersion'],chunk['xPos'],chunk['zPos'])==(3955,cx,cz),'exact corrected signed raw native chunk');cache[k]={sec['Y']:sec['block_states'] for sec in chunk['sections']}
     state=cache[k].get(y//16);actual='minecraft:air'
     if state is not None:
      pal=state['palette'];index=(y%16)*256+(zv%16)*16+(x%16);v=0 if len(pal)==1 else decode_words(state['data'],max(4,(len(pal)-1).bit_length()),4096)[index];need(0<=v<len(pal),'native exact palette index');entry=pal[v];actual=entry['Name']
      if mat=='minecraft:stripped_spruce_log':need(entry.get('Properties',{}) in ({},{'axis':'y'}),'exact standing log orientation')
      elif mat in ('minecraft:clay','minecraft:dirt','minecraft:fern','minecraft:copper_ore','minecraft:air'):need(not entry.get('Properties'),'exact propertyless physical guard')
     need(actual==mat,f'wrong starter raw guard {name,x,y,zv,mat,actual}')

  self.identity=h(canonical(dict(schema=SCHEMA,stage=self.sources.stage,geometry=self.sources.geometry,packset=self.sources.packset,issue=self.issue.identity,sites={k:asdict(v) for k,v in sorted(self.sites.items())})))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('terrain',type=Path);p.add_argument('providers',type=Path);a=p.parse_args();b=Book(a.stage,a.terrain.read_bytes(),a.providers.read_bytes());print(json.dumps(dict(stage=a.stage,source=b.identity,sites=[asdict(x) for x in b.sites.values()],runtime=False),sort_keys=True))
