from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from dataclasses import replace
import os,unittest
from capture_supply_journal import *
from capture_ball_economy_review import Request,METAL,BALL,COBBLEMON,SURVEY
u0=lambda n:str(UUID(int=n))
class Host:
 def __init__(self,reg,realm='Articuno'):
  self.reg=reg;self.hit=None;self.proof=None;self.early=False;self.state={}
  for i in (1,2):
   cells=[None]*41;cells[0]=Cell(METAL,'e'*64,2,False);cells[40]=Cell(RAW,'f'*64,3,False);cells[10]=Cell(APR,reg.get(APR),4,True);cells[11]=Cell(METAL,reg.get(METAL),1,True);self.state[u0(i)]=Snapshot(u0(i),reg.world,realm,3,1,1,0,None,tuple(cells),(0,0,0,0))
 def snapshot(self,owner):return self.state[owner]
 def fresh_authorized(self,*a):return True
 def native_hit(self,*a):return self.hit
 def verified_native_node_scope(self,*a):return True
 def exact_craft_scope(self,*a):return True
 def exclusive_started(self,*a):return True
 def confirmed_no_native_attempt(self,*a):return True
 def saved_world_tick(self,p):return p.hit.tick if type(p) is HarvestPlan else p.request.tick+p.work_ticks-(1 if self.early else 0)
 def saved_same_file(self,*a):return self.proof
 def exact_still_frozen(self,*a):return True
 def take(self,owner,node,t,marker=40):
  self.hit=Hit(event_id(owner,node,u0(marker),t),owner,self.reg.world,self.state[owner].realm,u0(20),node,u0(marker),t,True,True,True,True);return self.hit.nonce
 def commit(self,p):self.proof=Saved(nonce(p),h(canon(asdict(p))),p.after,'a'*64,True,True,True);self.state[p.before.owner]=p.after
class CaptureSupplyTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  jar=os.getenv('ORIGINS_RELEASED_COBBLEMON');geo=os.getenv('ORIGINS_FINAL_PHYSICAL_GEOMETRY')
  if not jar or not geo:raise unittest.SkipTest('exact source jar + final map required')
  cls.review=Review(Path(jar).read_bytes(),Path(geo).read_bytes(),SURVEY.read_bytes());cls.reg=StockRegistry(u0(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
 def test_legitimate_route_credits_no_replay(self):
  host=Host(self.reg)
  with TemporaryDirectory() as tmp:
   path=Path(tmp)/'stock';j=Journal(path,self.review,self.reg,create=True);j.enroll(host,u0(1));j.enroll(host,u0(2));r=Request(u0(3),u0(1),self.reg.world,'Articuno','artisan_assemble',1,True,True,True,True)
   with self.assertRaises(ValueError):j.prepare_craft(host,r)
   nodes=[k for k,n in self.review.nodes.items() if n['realm']=='Articuno'];t=100
   for idx,node in enumerate(nodes):
    self.assertIsNone(j.harvest(host,u0(1),host.take(u0(1),node,t,40+idx)))
    if idx==0:
     with self.assertRaises(ValueError):j.harvest(host,u0(2),host.take(u0(2),node,t+6,60))
    self.assertIsNone(j.harvest(host,u0(1),host.take(u0(1),node,t+10,40+idx)));p=j.harvest(host,u0(1),host.take(u0(1),node,t+20,40+idx));j.start(host,nonce(p))
    if idx==0:
     j.close();j=Journal(path,self.review,self.reg)
     with self.assertRaises(ValueError):j.recover(host,nonce(p))
     with self.assertRaises(ValueError):j.harvest(host,u0(2),host.take(u0(2),node,1500,60))
    host.commit(p);j.recover(host,nonce(p));j.recover(host,nonce(p));t+=40
   self.assertEqual(j.owner(u0(1))[3],(4,1,0,0));cancelled=replace(r,nonce=u0(9),action='blacksmith_refine',tick=390);j.prepare_craft(host,cancelled);before=j.owner(u0(1));self.assertEqual(j.cancel_prepared(host,cancelled.nonce),before)
   with self.assertRaises(ValueError):j.prepare_craft(host,cancelled)
   r=replace(r,nonce=u0(10),action='blacksmith_refine',tick=400);p=j.prepare_craft(host,r);host.early=True
   with self.assertRaises(ValueError):j.start(host,r.nonce)
   host.early=False;j.start(host,r.nonce);host.commit(p);j.recover(host,r.nonce);self.assertEqual(j.owner(u0(1))[3],(4,0,1,0));r=replace(r,nonce=u0(11),action='artisan_assemble',tick=450);p=j.prepare_craft(host,r);j.start(host,r.nonce);host.commit(p);j.recover(host,r.nonce);self.assertEqual(j.owner(u0(1))[3],(0,0,0,4));self.assertEqual(sum(c.count for c in host.snapshot(u0(1)).cells if c and c.item==BALL),4);self.assertEqual(host.snapshot(u0(1)).cells[0].digest,'e'*64);self.assertEqual(host.snapshot(u0(1)).cells[40].digest,'f'*64)
   with self.assertRaises(ValueError):j.prepare_craft(host,replace(r,nonce=u0(12)))
   with self.assertRaises(ValueError):j.start(host,r.nonce)
   self.assertEqual(j.recover(host,r.nonce)[3],(0,0,0,4));j.close()
if __name__=='__main__':unittest.main()
