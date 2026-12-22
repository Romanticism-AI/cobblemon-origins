"""Real SQLite paired owner fence + earned credit barter, synthetic host/files only."""
from dataclasses import replace,asdict
from hmac import digest
from tempfile import TemporaryDirectory
from pathlib import Path
from uuid import UUID
import json,unittest
from capture_ball_economy_review import *
from capture_supply_journal import nonce
from capture_stock_proof_bridge import CaptureStockProofBridge
from test_capture_stock_proof_bridge import JournalHost
from capture_stock_barter import (CaptureSupplyWithBarter,Request as BarterRequest,
 projection,pair_plans,Wire,fields,joint_proof,credit_head,DOMAIN as BARTER_DOMAIN)
from stage33_owner_fence import OwnerFenceJournal,LANES,DOMAIN as FENCE_DOMAIN,canonical as fence_canonical
from capture_ball_throw_journal import ThrowRequest

def id(n):return str(UUID(int=n))
class FenceHost:
 def __init__(self):self.ledger=None;self.plan=None;self.pair=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return s in self.ledger.durable_joint(self.plan,*self.pair)
 def independent_joint_native_commit(self,a,b):return (a,b)==self.ledger.durable_joint(self.plan,*self.pair)
class Host(JournalHost):
 def __init__(self,registry,key):super().__init__(registry,key);self.consent=True;self.freeze=True
 def exact_barter_consent_scope(self,p):return self.consent
 def exact_joint_native_frozen(self,p,proof):return self.freeze
class BarterTest(unittest.TestCase):
 def setUp(self):
  self.reg=StockRegistry(id(99),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
  self.native_key=b'z'*32;self.stock_key=b'k'*32
  self.keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))};self.coordinator=b'y'*32
  self.review=object.__new__(Review);s=json.loads(SURVEY.read_bytes());self.review.survey_sha=SURVEY_SHA;self.review.recipe_sha=RECIPE
  self.review.nodes={n['id']:{**n,'realm':realm} for realm,r in s['realms'].items() for n in r['nodes']}
 def proof(self,p,side,fence_plan,t):
  s=getattr(p,side);session=p.request.apricornSession if side=='apricorn' else p.request.metalSession
  body=fields(self.reg,p,side,fence_plan,t);body['nativeFileSha']=h((side+' fixture file').encode())
  raw=canon(body);return Wire(raw,digest(self.native_key,BARTER_DOMAIN+raw,'sha256'))
 def tag(self,p):return digest(self.keys['CAPTURE_BARTER'],FENCE_DOMAIN+b'PLAN\0'+fence_canonical(p.body()),'sha256')
 def settle_tag(self,s):return digest(self.keys['CAPTURE_BARTER'],FENCE_DOMAIN+b'SETTLE\0'+fence_canonical(s.body()),'sha256')
 def earn(self,j,host,bridge,owner,node,t,marker):
  self.assertIsNone(j.harvest(bridge,owner,host.take(owner,node,t,marker)));self.assertIsNone(j.harvest(bridge,owner,host.take(owner,node,t+8,marker)))
  p=j.harvest(bridge,owner,host.take(owner,node,t+16,marker));j.start(bridge,nonce(p))
  host.make_proof(p,'harvest_apricorn' if p.item==APR else 'harvest_raw_copper',p.hit.session,p.hit.tick,0);host.state[owner]=p.after;j.recover(bridge,nonce(p))
 def craft(self,j,host,bridge,owner,action,t,nonce_id):
  r=Request(id(nonce_id),owner,self.reg.world,'Articuno',action,t,True,True,True,True)
  p=j.prepare_craft(bridge,r);j.start(bridge,r.nonce);host.make_proof(p,action,id(20),t+p.work_ticks,0);host.state[owner]=p.after;j.recover(bridge,r.nonce)
 def test_unearned_full_or_aliased_offer_refuses(self):
  cells=[None]*41;cells[0]=Cell(APR,self.reg.get(APR),8,True);a=Snapshot(id(1),self.reg.world,'Articuno',3,1,1,3,id(300),tuple(cells),(0,0,0,0))
  metal=[None]*41;metal[0]=Cell(METAL,self.reg.get(METAL),2,True);b=Snapshot(id(2),self.reg.world,'Articuno',3,1,1,3,id(301),tuple(metal),(0,0,2,0))
  req=BarterRequest(id(200),self.reg.world,'Articuno',id(1),id(201),id(202),id(2),id(203),id(204),2000,2070)
  with self.assertRaises(ValueError):projection(self.reg,req,a,b)
  a=replace(a,credits=(8,0,0,0));self.assertEqual(projection(self.reg,req,a,b).apricorn.after.credits,(4,0,1,0))
  with self.assertRaises(ValueError):projection(self.reg,replace(req,metalOwner=id(1)),a,b)
  # Offered stack keeps remainder; no free slot for receiver material.
  full=[Cell('minecraft:stone','f'*64,64,False) for _ in range(41)];full[0]=cells[0];a=replace(a,cells=tuple(full))
  with self.assertRaises(ValueError):projection(self.reg,req,a,b)
  # Offhand physical stock cannot fund an earned offer.
  wrong=[None]*41;wrong[40]=cells[0];a=replace(a,cells=tuple(wrong))
  with self.assertRaises(ValueError):projection(self.reg,req,a,b)
 def test_two_party_exact_earned_credit_conservation(self):
  host=Host(self.reg,self.stock_key);bridge=CaptureStockProofBridge(host,self.reg,self.stock_key);fh=FenceHost()
  with TemporaryDirectory() as temp:
   fp=Path(temp)/'fence';sp=Path(temp)/'stock'
   f=OwnerFenceJournal(fp,self.reg.world,id(100),self.keys,self.coordinator,fh)
   j=CaptureSupplyWithBarter(sp,self.review,self.reg,f,self.native_key,create=True);fh.ledger=j
   try:
    j.enroll(bridge,id(1));j.enroll(bridge,id(2))
    nodes=[n for n,r in self.review.nodes.items() if r['realm']=='Articuno'];apr=nodes[:4];cu=nodes[-1]
    for epoch in (100,1500):
     for i,node in enumerate(apr):self.earn(j,host,bridge,id(1),node,epoch+i*40,40+i)
     self.earn(j,host,bridge,id(2),cu,epoch+180,50)
    # A has eight earned Apricorns; B has two earned raw copper; refine both.
    self.craft(j,host,bridge,id(2),'blacksmith_refine',1800,80)
    self.craft(j,host,bridge,id(2),'blacksmith_refine',1860,81)
    self.assertEqual(j.owner(id(1))[3],(8,0,0,0));self.assertEqual(j.owner(id(2))[3],(0,0,2,0))
    req=BarterRequest(id(200),self.reg.world,'Articuno',id(1),id(201),id(202),id(2),id(203),id(204),2000,2070)
    p=projection(self.reg,req,host.state[id(1)],host.state[id(2)]);self.assertEqual(p.apricorn.after.credits,p.metal.after.credits);self.assertEqual(p.apricorn.after.credits,(4,0,1,0))
    with self.assertRaises(ValueError):projection(self.reg,replace(req,realm='Zapdos'),host.state[id(1)],host.state[id(2)])
    a,b=pair_plans(self.reg,p,f.deployment,1,1);fh.plan=p;fh.pair=(a,b)
    self.assertNotEqual(credit_head(self.reg,p.apricorn.before),credit_head(self.reg,p.apricorn.after))
    self.assertNotEqual(credit_head(self.reg,p.apricorn.after),credit_head(self.reg,p.metal.after))
    host.consent=False
    with self.assertRaises(ValueError):j.reserve_barter(host,p,a,self.tag(a),b,self.tag(b),2000)
    host.consent=True
    j.reserve_barter(host,p,a,self.tag(a),b,self.tag(b),2000)
    self.assertEqual(f.outstanding(id(1))[1],f.outstanding(id(2))[1]);self.assertFalse(j.free(id(1),id(900)))
    with self.assertRaises(ValueError):j.prepare_craft(bridge,Request(id(400),id(1),self.reg.world,'Articuno','artisan_assemble',2001,True,True,True,True))
    j.start_barter(host,p,a,self.tag(a),b,self.tag(b),2010)
    aw,bw=self.proof(p,'apricorn',a,2011),self.proof(p,'metal',b,2011)
    # Restart with shared paired STARTED fence. One invalid/absent side or
    # lost native freeze never spends either credit and never releases either.
    j.close();f.close();f=OwnerFenceJournal(fp,self.reg.world,id(100),self.keys,self.coordinator,fh)
    j=CaptureSupplyWithBarter(sp,self.review,self.reg,f,self.native_key);fh.ledger=j
    with self.assertRaises(ValueError):j.recover_barter(host,p,a,b,aw,replace(bw,tag=b'x'*32))
    self.assertEqual(j.owner(id(1))[3],(8,0,0,0));self.assertEqual(j.owner(id(2))[3],(0,0,2,0))
    self.assertIsNotNone(f.outstanding(id(1)));self.assertIsNotNone(f.outstanding(id(2)))
    with self.assertRaises(ValueError):j.recover_barter(host,p,a,b,aw,self.proof(p,'metal',b,2012))
    with self.assertRaises(ValueError):j.recover_barter(host,p,a,b,aw,self.proof(p,'metal',replace(b,deployment=id(999)),2011))
    host.freeze=False
    with self.assertRaises(ValueError):j.recover_barter(host,p,a,b,aw,bw)
    host.freeze=True;host.state[id(1)]=p.apricorn.after;host.state[id(2)]=p.metal.after
    settlements=j.recover_barter(host,p,a,b,aw,bw);self.assertEqual(j.owner(id(1))[3],(4,0,1,0));self.assertEqual(j.owner(id(2))[3],(4,0,1,0))
    self.assertIsNotNone(f.outstanding(id(1)));self.assertIsNotNone(f.outstanding(id(2)))
    j.close();f.close();f=OwnerFenceJournal(fp,self.reg.world,id(100),self.keys,self.coordinator,fh)
    j=CaptureSupplyWithBarter(sp,self.review,self.reg,f,self.native_key);fh.ledger=j
    self.assertEqual(j.recover_barter(host,p,a,b,aw,bw),settlements)
    sa,sb=settlements;self.assertEqual(f.settle_pair(sa,self.settle_tag(sa),sb,self.settle_tag(sb)),'settled')
    self.assertIsNone(f.outstanding(id(1)));self.assertIsNone(f.outstanding(id(2)))
    self.assertEqual(f.settle_pair(sa,self.settle_tag(sa),sb,self.settle_tag(sb)),'replay')
    # Both specialized parties can assemble the exact recipe independently
    # after a true joint paid trade using conserved credits.
    self.craft(j,host,bridge,id(1),'artisan_assemble',2100,82);self.craft(j,host,bridge,id(2),'artisan_assemble',2160,83)
    self.assertEqual(j.owner(id(1))[3],(0,0,0,4));self.assertEqual(j.owner(id(2))[3],(0,0,0,4))
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
