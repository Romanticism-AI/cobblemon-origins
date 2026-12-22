"""Distinct Stage33 OFF commercial qualification source; no legacy profile or authority alias."""
from dataclasses import dataclass,asdict
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json,re,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','continental','economy','platform','qa','runtime','zapdos')]
from stage33_cook_paid import GEOMETRY,STAGE,PACKSET,h,sh
from stage33_owner_fence import canonical,uid
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload,chunk_key
from iceglass_commercial_miner import BENCH,FACE,STANCE,MAX_USES,Order,Tool,PICK
from final_gather_node_coordinator import need
Q='ORIGINS-Iceglass-Physical-Qualification-OFF.zip';C='ORIGINS-Iceglass-Commercial-Input-OFF.zip'
QUAL='bb77a903bd0e99d5305f2f0f3db0391953b7df93df1b69d6b628abf0c6e40942'
COM='dbe9e82b5943699c7aa03bb911561440f581a3c9048b4898ec2fe69575a1aa7f'
SCHEMA='origins/stage33-frostiron-source/1'
GUARD=re.compile(r'^execute unless block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+) run return 0$',re.M)
class Book:
 def __init__(self,geometry,final):
  need(type(geometry) is bytes and h(geometry)==GEOMETRY and type(final) is bytes and h(final)==PACKSET,'exact independently reviewed Stage33 terrain and final provider packset')
  with ZipFile(BytesIO(final)) as f:
   q=f.read('REVIEW_ONLY/'+Q);c=f.read('REVIEW_ONLY/'+C)
   need(h(q)==QUAL and h(c)==COM,'exact current commercial sources')
  wants=[];source=[]
  for name,b in ((Q,q),(C,c)):
   with ZipFile(BytesIO(b)) as z:
    file=next(n for n in z.namelist() if n.endswith('/shape.mcfunction'));cmd=z.read(file).decode()
    shape=[(*map(int,(x,y,z)),block) for x,y,z,block in GUARD.findall(cmd)]
    need(len(shape)==(44 if name==Q else 4) and len(set(shape))==len(shape),'exact signed shelf or workface state count')
    wants+=shape;source.append((name,h(b),len(shape)))
    lines=[line for n in z.namelist() if n.endswith('.mcfunction') for line in z.read(n).decode().splitlines()]
    need(not any(re.search(r'(?:^| run )(?:give |clear |setblock |item replace |item modify )',line) for line in lines),'unexpected provider native mutation')
  need((FACE[0],FACE[1],FACE[2],'minecraft:terracotta') in wants and (-1677,117,-1655,'minecraft:smithing_table') in wants and (BENCH[0],BENCH[1],BENCH[2],'minecraft:air') in wants,'unexpected workface or service stance')
  with ZipFile(BytesIO(geometry)) as z:
   meta=json.loads(z.read('geometry-receipt.json'));cache={};proof=[]
   for x,y,zv,block in wants:
    cx,cz=x//16,zv//16;name=f'region/r.{cx//32}.{cz//32}.mca';k=(cx,cz)
    if k not in cache:
     data=z.read(name);need(h(data)==meta['regions'][name]['sha256'],'signed source raw region')
     cache[k]=parse_chunk(payload(records(data)[chunk_key(cx,cz)]),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True)
    actual=cache[k].get((x%16,y,zv%16),'minecraft:air');need(actual==block,f'commercial source state mismatch {(x,y,zv,block,actual)}')
    proof.append([x,y,zv,block])
  self.geometry=GEOMETRY;self.stage=STAGE;self.packset=PACKSET;self.source=tuple(source);self.guards=tuple(tuple(v) for v in proof);self.proof=h(canonical(proof))
 @property
 def identity(self):return h(canonical(dict(schema=SCHEMA,geometry=self.geometry,stage=self.stage,packset=self.packset,sources=self.source,guards=self.proof)))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('geometry',type=Path);p.add_argument('final',type=Path);a=p.parse_args();b=Book(a.geometry.read_bytes(),a.final.read_bytes());print(json.dumps(dict(schema=SCHEMA,identity=b.identity,geometry=b.geometry,stage=b.stage,packset=b.packset,source=b.source,guardSHA=b.proof,guards=len(b.guards),nativeActive=False),sort_keys=True))
