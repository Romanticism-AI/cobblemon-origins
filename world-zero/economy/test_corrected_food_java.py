"""Actual native nine bed item fingerprints and compressed same-file goldens.
Synthetic hit/host; no live marker activation or native player."""
from argparse import ArgumentParser
from pathlib import Path
import os,sys,json,unittest
WORLD=Path(__file__).resolve().parents[1];sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform','qa','zapdos','runtime')]
from corrected_food_nodes import *
from corrected_profession_sources import PITH,WOODLAND
from test_corrected_resource_markers import marker_row
from uuid import UUID
U=lambda n:str(UUID(int=n))
def one(book):
 owner,world,session,deploy=map(U,(3,1,4,2));other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);result=[];prior=''
 for i,site in enumerate(book.sites.values(),1):
  seat,row=marker_row(book.sources.stage,'FOOD',site.key);marker=seat.marker;tick=100*i;q=Hit(book.sources.stage,book.sources.geometry,book.sources.packset,book.identity,deploy,h(row['raw'].encode()),event_id(book.sources.stage,book.sources.geometry,owner,site.key,marker,tick),owner,world,session,site.key,marker,site.realm,tick,0,'a'*64,True,True,True,True,'EMPTY');n=transition(site,Node(),q)
  tick+=9;q=replace(q,event=event_id(book.sources.stage,book.sources.geometry,owner,site.key,marker,tick),tick=tick)
  if site.realm==3:n=transition(site,n,q);tick+=9;q=replace(q,event=event_id(book.sources.stage,book.sources.geometry,owner,site.key,marker,tick),tick=tick)
  cells=[other]*41;cells[17]=None;order=replace(transition(site,n,q,tuple(cells),7),priorEvent=prior,priorSharedRevision=i-1);scope=Plan(book.sources.stage,book.sources.geometry,book.sources.packset,world,deploy,owner,session,q.event,'FOOD_HARVEST',i,tick,tick+60,h(canonical(asdict(order))));result.append((order,scope,tick+1));prior=q.event
 return result
def fixture():
 providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();out=[]
 for stage,var in ((PITH,'ORIGINS_CORRECTED_PITH'),(WOODLAND,'ORIGINS_CORRECTED_WOODLAND')):
  out.extend(one(Book(stage,Path(os.environ[var]).read_bytes(),providers)))
 return out
def generate(path):Path(path).write_bytes(canonical([dict(fields=fields(o,s,tick),before=[asdict(c) if c else None for c in o.inventory_before],after=[asdict(c) if c else None for c in o.inventory_after]) for o,s,tick in fixture()])+b'\n')
class Test(unittest.TestCase):
 def test_nine_native_same_file(self):
  path=os.getenv('ORIGINS_CORRECTED_FOOD_JAVA_GOLDEN')
  if not path:self.skipTest('native Java detached golden required')
  rows=[json.loads(r.split('CORRECTED_FOOD_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_FOOD_GOLDEN ' in r];self.assertEqual(len(rows),18)
  for (o,s,tick),m in zip(fixture(),rows):
   self.assertIs(m['fixtureOnly'],True);self.assertIs(m['nativeGameSave'],False);raw=m['raw'].encode('ascii');v=verify(o,s,tick,Wire(raw,bytes.fromhex(m['tag'])),b'n'*32);self.assertEqual(v.native_file,json.loads(raw)['nativeFileSha'])
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args()
 if a.emit_path:generate(a.emit_path)
 else:unittest.main(argv=[__file__,*rest])
