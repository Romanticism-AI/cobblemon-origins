"""Exact old-wet to final-stage observation; not a native lease or transport repin."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
for sub in ('platform','continental','economy'):sys.path.insert(0,str(WORLD/sub))
from galespine_lee_spall import records,payload
from author_meltwater_physical_sources import decode
from audit_frostpine_meltwater import BOWL,STANCES,NEIGHBORS
OLD='8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994'
FINAL='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
REGION='region/r.-3.-1.mca';PACKET='4bf65eb49cf5a9fcda06fdb6397f25a98256049d7f27e954707a334a275d47fe'
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def audit(old,final,stage):
 need(tuple(h(x.read_bytes()) for x in (old,final,stage))==(OLD,FINAL,STAGE),'exact independent old/final and stage sources required')
 with ZipFile(old) as a,ZipFile(final) as b,ZipFile(stage) as c:
  ra=a.read(REGION);rb=b.read(REGION);need(ra!=rb and rb==c.read('ORIGINS-Staged-Physical-33-OFF/'+REGION),'region distinct and stage exact')
  oa=records(ra)[143];ob=records(rb)[143];need(oa==ob and h(oa)==PACKET,'old reviewed exact wet packet changed')
  m=json.loads(c.read('STAGED-Review-Proof.json'));need(m['geometry']==FINAL and not m['nativeHostMounted'] and not m['mountAuthorized'] and m['nativeSourceWater']==5,'stage OFF authority mismatch')
  vox=decode(payload(ob),-81,-28,wet=True)
 rim={(x+dx,y,z+dz) for x,y,z in BOWL for dx,dz in NEIGHBORS}-BOWL
 checks=[(p,'minecraft:water') for p in BOWL]+[(p,'minecraft:tuff') for p in rim]+[((x,y-1,z),'minecraft:stone') for x,y,z in BOWL]+[((x,y+i,z),'minecraft:air') for x,y,z in BOWL|rim for i in (1,2)]+[((x,y-1,z),'minecraft:tuff') for x,y,z in STANCES]+[((x,y+i,z),'minecraft:air') for x,y,z in STANCES for i in (0,1,2)]
 need(all(x//16==-81 and z//16==-28 and vox.get((x%16,y,z%16),'minecraft:air')==material for (x,y,z),material in checks),'exact local water/floor/rim/retreat witness mismatch')
 return dict(schema='origins/final-meltwater-off-review/1',oldWet=OLD,final=FINAL,stage=STAGE,priorRegion=h(ra),finalRegion=h(rb),unchangedRawPacket=PACKET,exactWitnesses=len(checks),waterSources=5,bankStances=2,legacyTransportRepinned=False,nativeHostMounted=False,serverStarted=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('old',type=Path);p.add_argument('final',type=Path);p.add_argument('stage',type=Path);a=p.parse_args();print(json.dumps(audit(a.old,a.final,a.stage),sort_keys=True))
