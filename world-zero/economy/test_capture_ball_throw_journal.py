import os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace,asdict
from test_capture_supply_journal import Host,u0
from capture_supply_journal import nonce,HarvestPlan,SCHEMA as OLD_SCHEMA
from capture_ball_economy_review import Review,StockRegistry,GEOMETRY,COBBLEMON,SURVEY,ITEMS,BALL,APR,RAW,Request,canon,h
from capture_ball_throw_journal import CaptureSupplyWithThrows,ThrowRequest,ThrowStarted,ThrowSaved
class ThrowHost(Host):
 def __init__(self,registry):super().__init__(registry);self.throw=None;self.saved=None
 def authorized_selected_capture_stock(self,p):return True
 def actual_throw_start(self,p):return self.throw
 def exact_throw_frozen(self,*args):return True
 def saved_throw_same_file(self,*args):return self.saved
 def confirmed_no_throw(self,*args):return True
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  jar=os.getenv('ORIGINS_RELEASED_COBBLEMON');geo=os.getenv('ORIGINS_FINAL_PHYSICAL_GEOMETRY')
  if not jar or not geo:raise unittest.SkipTest('exact source jar + final geometry required')
  cls.review=Review(Path(jar).read_bytes(),Path(geo).read_bytes(),SURVEY.read_bytes());cls.reg=StockRegistry(u0(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
 def test_actual_earned_stock_then_one_throw(self):
  host=ThrowHost(self.reg);owner=u0(1)
  with TemporaryDirectory() as tmp:
   path=Path(tmp)/'stock';j=CaptureSupplyWithThrows(path,self.review,self.reg,create=True);j.enroll(host,owner)
   # No credit from preexisting stock: fake inventory-only Poké Ball refuses.
   s=host.state[owner];cells=list(s.cells);cells[1]=__import__('capture_ball_economy_review').Cell(BALL,self.reg.get(BALL),1,True);host.state[owner]=replace(s,cells=tuple(cells))
   with self.assertRaises(ValueError):j.reserve_throw(host,ThrowRequest(u0(90),owner,self.reg.world,'Articuno',u0(20),1,1))
   host.state[owner]=s;nodelist=[k for k,v in self.review.nodes.items() if v['realm']=='Articuno'];tick=100
   for idx,node in enumerate(nodelist):
    self.assertIsNone(j.harvest(host,owner,host.take(owner,node,tick,40+idx)));self.assertIsNone(j.harvest(host,owner,host.take(owner,node,tick+10,40+idx)));p=j.harvest(host,owner,host.take(owner,node,tick+20,40+idx));j.start(host,nonce(p));host.commit(p);j.recover(host,nonce(p));tick+=40
   for n,action,t in ((10,'blacksmith_refine',400),(11,'artisan_assemble',450)):
    r=Request(u0(n),owner,self.reg.world,'Articuno',action,t,True,True,True,True);p=j.prepare_craft(host,r);j.start(host,r.nonce);host.commit(p);j.recover(host,r.nonce)
   self.assertEqual(j.owner(owner)[3],(0,0,0,4));slot=next(i for i,c in enumerate(host.snapshot(owner).cells[:9]) if c is not None and c.item==BALL)
   req=ThrowRequest(u0(80),owner,self.reg.world,'Articuno',u0(20),slot,600);p,state,proof=j.reserve_throw(host,req);self.assertEqual(state,'RESERVED');self.assertEqual(len(proof),64);self.assertEqual(j.owner(owner)[3],(0,0,0,4))
   with self.assertRaises(ValueError):j.reserve_throw(host,replace(req,nonce=u0(81)))
   with self.assertRaises(ValueError):j.prepare_craft(host,replace(r,nonce=u0(82),tick=600))
   before=j.owner(owner);self.assertEqual(j.cancel_unstarted_throw(host,req.nonce),before)
   req=replace(req,nonce=u0(83),tick=601);p,state,proof=j.reserve_throw(host,req);host.throw=ThrowStarted(req.nonce,u0(84),u0(85),u0(86),602,'a'*64);_,started=j.start_throw(host,req.nonce)
   j.close();j=CaptureSupplyWithThrows(path,self.review,self.reg)
   try:
    with self.assertRaises(ValueError):j.recover_throw(host,req.nonce)
    host.saved=ThrowSaved(req.nonce,h(canon(asdict(p))),started,p.after,'b'*64,True,True,True,True);host.state[owner]=p.after
    result=j.recover_throw(host,req.nonce);self.assertEqual(result[3],(0,0,0,3));self.assertEqual(j.recover_throw(host,req.nonce),result)
    self.assertEqual(host.snapshot(owner).cells[0].digest,'e'*64);self.assertEqual(host.snapshot(owner).cells[40].digest,'f'*64)
   finally:j.close()
if __name__=='__main__':unittest.main()
