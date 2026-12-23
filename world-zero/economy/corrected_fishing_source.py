"""Distinct corrected Woodland starter Fishing source. Exact raw water and bank.
No legacy Stage33 lease, no spawn or player XP yet; actual runtime remains OFF.
"""
from corrected_profession_sources import CorrectedSources,canonical,need,h
from corrected_owner_fence import WOODLAND
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('platform','continental','qa')]
from audit_frostpine_meltwater import BOWL,STANCES,NEIGHBORS
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import NBT,decode_words
SCHEMA='origins/corrected-woodland-fishing-source/1';SITE='lower-meltwater-pocket';ROOT='F005';SPECIES='cobblemon:psyduck';CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
class Book:
 def __init__(self,stage,terrain,providers,catalog):
  need(stage==WOODLAND,'exact corrected Woodland review; no historical aliases');self.sources=CorrectedSources(stage,terrain,providers)
  need(type(catalog)is bytes and h(catalog)==CATALOG,'exact signed species catalogue');c=json.loads(catalog);rows=[r for r in c['registry'] if r['id']==ROOT and r['species']=='Psyduck' and r['approval']=='user_approved' and 'Water' in r['types'] and 'Articuno' in r['realms']];need(len(rows)==1,'exact eligible standard F005')
  rim={(x+dx,y,z+dz) for x,y,z in BOWL for dx,dz in NEIGHBORS}-BOWL
  guards={p:('minecraft:water',{'level':'0'}) for p in BOWL}
  guards.update({p:('minecraft:tuff',{}) for p in rim});guards.update({(x,y-1,z):('minecraft:stone',{}) for x,y,z in BOWL})
  guards.update({(x,y+i,z):('minecraft:air',{}) for x,y,z in BOWL|rim for i in (1,2)});guards.update({(x,y-1,z):('minecraft:tuff',{}) for x,y,z in STANCES});guards.update({(x,y+i,z):('minecraft:air',{}) for x,y,z in STANCES for i in (0,1,2)})
  # Corrected woodland deliberately authorizes the new exact rooted shoreline
  # ecology, not the old all-air rim. Neither rooted column is a bank stance.
  for x,z in ((-1289,-442),(-1286,-440)):
   guards[x,105,z]=('minecraft:moss_block',{});guards[x,106,z]=('minecraft:fern',{})
  need(all((x,105,z) not in STANCES for x,z in ((-1289,-442),(-1286,-440))),'no rooted bank obstruction')
  need(len(guards)==49,f'exact independent water/bank raw witness count {len(guards)}')
  with ZipFile(BytesIO(terrain)) as z:
   name='region/r.-3.-1.mca';raw=z.read(name);meta=json.loads(z.read('geometry-receipt.json'));need(h(raw)==meta['regions'][name]['sha256'],'exact corrected signed fishing region');r=records(raw);packet=r[chunk_key(-81,-28)];s=NBT(payload(packet));v=s.root();need(not s.s.read(1) and (v['DataVersion'],v['xPos'],v['zPos'])==(3955,-81,-28),'exact 1.21.1 raw fishing packet')
   sections={a['Y']:a['block_states'] for a in v['sections']}
   for (x,y,zv),(mat,props) in sorted(guards.items()):
    need((x//16,zv//16)==(-81,-28),'unexpected separate native fishing packet');sec=sections.get(y//16);entry={'Name':'minecraft:air'}
    if sec is not None:
     pal=sec['palette'];i=0 if len(pal)==1 else decode_words(sec['data'],max(4,(len(pal)-1).bit_length()),4096)[(y%16)*256+(zv%16)*16+(x%16)];need(0<=i<len(pal),'native exact fishing palette');entry=pal[i]
    need((entry['Name'],entry.get('Properties',{}))==(mat,props),f'actual raw fishing cell changed {(x,y,zv)} {entry}')
  self.guards=tuple((p,m,a) for p,(m,a) in sorted(guards.items()));self.identity=h(canonical(dict(schema=SCHEMA,stage=stage,geometry=self.sources.geometry,packset=self.sources.packset,catalog=CATALOG,site=SITE,root=ROOT,species=SPECIES,region=h(raw),packet=h(packet),guards=self.guards,bank=STANCES,water=sorted(BOWL),mode='FISHING_WILD_REVIEW_NO_CAPTURE',level=3,award=8,cooldown=600)))
  self.source=self.identity;self.region=h(raw);self.packet=h(packet)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('terrain',type=Path);p.add_argument('providers',type=Path);p.add_argument('catalog',type=Path);a=p.parse_args();b=Book(WOODLAND,a.terrain.read_bytes(),a.providers.read_bytes(),a.catalog.read_bytes());print(json.dumps(dict(source=b.identity,region=b.region,packet=b.packet,guards=len(b.guards),runtime=False),sort_keys=True))
