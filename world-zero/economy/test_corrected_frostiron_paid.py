"""Pure corrected Frostiron economics; no live rank, receipt or geometry activation."""
from pathlib import Path
from uuid import UUID
import os,unittest
from corrected_frostiron_paid import *
from iceglass_slot_plan import digest as fp
U=lambda n:str(UUID(int=n))
class Test(unittest.TestCase):
 def test_rank_thresholds_earned_grade_and_wear(self):
  owner,world,deployment,session,serial,marker=map(U,range(1,7))
  qual=tuple(str(i)*64 for i in (1,2,3))
  cells=[None]*41;cells[0]=Cell(fp('{count:1,id:"minecraft:stone"}'),1)
  inv=InventorySlots(owner,session,world,0,1,tuple(cells))
  fixture=[]
  b=None
  if os.getenv('ORIGINS_COMMERCIAL_FIXTURE') or os.getenv('ORIGINS_COMMERCIAL_GOLDEN'):b=Book(*(Path(os.environ[k]).read_bytes() for k in ('ORIGINS_CORRECTED_WOODLAND','ORIGINS_CORRECTED_PROVIDER_CONTAINER')))
  def append(t):
   if b is None:return
   a=t.seat;p=SharedPlan(b.stage,b.geometry,b.packset,a.world,a.deployment,a.owner,a.session,a.nonce,LANES[a.action],len(fixture)+1,a.tick,a.tick+60,h(canonical(asdict(t))));fixture.append(dict(fields=fields(b,t,p,a.tick+1),plan=p.body(),before=asdict(t.projection.before),after=asdict(t.projection.after)))
  def q(n,action,tick,m=96,b=40,grade=1):return Seat(owner,world,deployment,session,U(n),serial,tick,action,grade,marker if action=='harvest' else None,0,6,m,b,qual,'d'*64)
  with self.assertRaises(ValueError):transition(q(10,'issue',100,m=95),None,Node(),inv,'e'*64)
  t=transition(q(10,'issue',100),None,Node(),inv,'e'*64);self.assertEqual(t.after.uses,18);append(t);h1=t.after;iv=t.projection.after;node=t.afterNode
  for base in (1000,2000):
   node=transition(q(base,'harvest',base),h1,node,iv,'e'*64);node=transition(q(base+1,'harvest',base+9),h1,node,iv,'e'*64)
   t=transition(q(base+2,'harvest',base+18),h1,node,iv,'e'*64);append(t);h1=t.after;iv=t.projection.after;node=t.afterNode
  self.assertEqual(h1.credits[2],2);self.assertEqual(h1.uses,12)
  with self.assertRaises(ValueError):transition(q(3000,'smelt',3000,b=39,grade=3),h1,node,iv,'e'*64)
  t=transition(q(3000,'smelt',3000,grade=3),h1,node,iv,'e'*64);self.assertEqual(t.after.credits,(0,0,0,0,0,1));append(t);t=transition(q(3100,'repair',3100,grade=3),t.after,t.afterNode,t.projection.after,'e'*64)
  append(t)
  self.assertEqual((t.after.uses,t.after.miner,t.after.smith),(18,18,24));self.assertEqual(t.after.credits,(0,)*6)
  self.assertEqual(set(LANES.values()),{'FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'})
  if os.getenv('ORIGINS_COMMERCIAL_FIXTURE'):Path(os.environ['ORIGINS_COMMERCIAL_FIXTURE']).write_bytes(canonical(fixture))
  if os.getenv('ORIGINS_COMMERCIAL_GOLDEN'):
   rows=[json.loads(x.split('CORRECTED_COMMERCIAL_GOLDEN ',1)[1]) for x in Path(os.environ['ORIGINS_COMMERCIAL_GOLDEN']).read_text().splitlines() if 'CORRECTED_COMMERCIAL_GOLDEN ' in x];self.assertEqual(len(rows),len(fixture))
   for row,actual in zip(fixture,rows):
    d=json.loads(actual['raw']);self.assertTrue(sh(d.pop('nativeFileSha')));self.assertEqual(canonical(d),canonical(row['fields']));self.assertEqual(bytes.fromhex(actual['tag']),digest(b'b'*32,(NATIVE+'\0').encode()+actual['raw'].encode(),'sha256'))
 def test_exact_actual_source_if_supplied(self):
  paths=os.getenv('ORIGINS_CORRECTED_WOODLAND'),os.getenv('ORIGINS_CORRECTED_PROVIDER_CONTAINER')
  if not all(paths):self.skipTest('exact source not restored')
  b=Book(*(Path(p).read_bytes() for p in paths));self.assertEqual(len(b.guards),48)
if __name__=='__main__':unittest.main()
