"""Exact source plus synthetic signed saved inventory on real SQLite, no player."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hmac import digest
from uuid import UUID
import os,unittest
import corrected_capture_stock as s
from corrected_capture_profession_progress import CaptureProfession,xp_amount
from corrected_owner_fence import LANES,DOMAIN,WOODLAND
from test_corrected_capture_stock import Host,U,H
class Test(unittest.TestCase):
 def test_paid_copper_rank_opportunity_cost(self):
  if not os.getenv('ORIGINS_CORRECTED_PROVIDER_CONTAINER'):self.skipTest('actual exact provider and geometry archive required')
  # Constructor signature includes actual geometry, providers, released Cobblemon registry JAR.
  b=s.Book(Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_COBBLEMON']).read_bytes())
  copper=next(k for k,v in b.nodes.items() if v['realm']=='Articuno' and v['resource']==s.RAW)
  apr=next(k for k,v in b.nodes.items() if v['realm']=='Articuno' and v['resource']==s.APR)
  keys={k:bytes([100+i])*32 for i,k in enumerate(('registry','hit','native','debit','ball'))};lanes={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};host=Host()
  with TemporaryDirectory() as tmp:
   f=s.CorrectedOwnerFenceJournal(Path(tmp)/'fence',U(2),U(4),b.stage,b.geometry,b.packset,lanes,b'Z'*32,host)
   reg=s.sign(s.REGISTRY,dict(scope=s.mode_scope(f),source=b.identity,units={x:H(i+1) for i,x in enumerate(s.ITEMS)},modeUnit=s.MODE_UNIT),keys['registry'])
   j=s.Journal(Path(tmp)/'stock',b,f,*reg,keys,create=True);host.ledger=j;j.enroll(host,U(1));rank=CaptureProfession(j);rev=0
   self.assertEqual(xp_amount(500,500),(720,576))
   wrong=next(k for k,v in b.nodes.items() if v['realm']!='Articuno' and v['resource']==s.RAW)
   n=s.hit_event(b.geometry,U(1),U(3),wrong,U(50),800);raw,tag=s.sign(s.HIT,dict(scope=s.mode_scope(f),source=b.identity,actor=U(1),session=U(3),event=n,node=wrong,marker=U(50),tick=800),keys['hit'])
   with self.assertRaises(ValueError):j.nursery_hit(host,raw,tag)
   def pay(action,source,nonce,tick):
    nonlocal rev
    rev+=1;o=s.order(b,host.state,nonce,action,source,0,tick,None,j.units);p=s.Plan(b.stage,b.geometry,b.packset,U(2),U(4),U(1),U(3),nonce,'CAPTURE_STOCK',rev,tick,tick+80,s.intent(b,o));j.prepare(host,p,o);tag=digest(lanes['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+s.canonical(p.body()),'sha256');f.reserve(p,tag,tick);f.start(p,tag,tick);j.start(host,p);r,_=j._row(p);saved=tick+40 if action in ('blacksmith_refine','artisan_assemble') else tick+1;host.wire=s.sign(s.NATIVE,dict(j.fields(p,o,r,saved),nativeFileSha=H(10000+rev)),keys['native']);host.state=o.after;v=j.recover(host,p)
    # Local receipt before shared release must not earn XP.
    old=rank.calculate(U(1));seal=digest(lanes['CAPTURE_STOCK'],DOMAIN+b'SETTLE\0'+s.canonical(v.body()),'sha256');self.assertEqual(f.settle(v,seal),'settled');new=rank.calculate(U(1));self.assertEqual(new.paidCopper-old.paidCopper,int(action=='harvest_raw_copper'));self.assertEqual(new.paidRefined-old.paidRefined,int(action=='blacksmith_refine'));self.assertEqual(j.recover(host,p),v);return new
   def harvest(node,base):
    for tick in (base,base+6,base+12):
     n=s.hit_event(b.geometry,U(1),U(3),node,U(50),tick);raw,tag=s.sign(s.HIT,dict(scope=s.mode_scope(f),source=b.identity,actor=U(1),session=U(3),event=n,node=node,marker=U(50),tick=tick),keys['hit']);proof=j.nursery_hit(host,raw,tag)
    self.assertIsNotNone(proof);return pay('harvest_raw_copper' if node==copper else 'harvest_apricorn',proof,n,tick)
   for i in range(20):
    result=harvest(copper,1000+i*1250)
    if i==18:self.assertLess(result.minerLevel,4)
   self.assertEqual((result.minerXP,result.minerLevel,result.smithXP,result.paidCopper),(100,4,0,20))
   for i in range(8):result=pay('blacksmith_refine',H(800),U(100+i),27000+i*100)
   self.assertEqual((result.smithXP,result.smithLevel,result.paidRefined),(40,3,8));self.assertEqual(host.state.credits,(0,12,8,0))
   for i in range(4):result=harvest(apr,30000+i*1250)
   result=pay('artisan_assemble',H(800),U(200),35000);self.assertEqual(host.state.credits,(0,12,7,4));self.assertEqual((result.minerXP,result.smithXP),(100,40))
   old=rank.calculate(U(1));j.close();j=s.Journal(Path(tmp)/'stock',b,f,*reg,keys);host.ledger=j;rank=CaptureProfession(j);self.assertEqual(rank.calculate(U(1)),old)
   j.close();f.close()
if __name__=='__main__':unittest.main()
