"""Actual SQLite node 3-hit lease/stock + shared wear/XP and repair continuity.
Native host and current packed source are explicitly synthetic fixtures.
"""
from tempfile import TemporaryDirectory
from pathlib import Path
from dataclasses import asdict,replace
from hmac import digest
from uuid import UUID
import unittest
from stage33_gather_continuity import *
from stage33_gather_node_bridge import Nodes,HostAdapter,n
from stage33_owner_fence import LANES,DOMAIN as FENCE
U=lambda x:str(UUID(int=x))
class FH:
 wear=None;nodes=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):
  try:return (self.nodes.durable_join(s.plan) if s.plan.lane=='HARVEST' else self.wear.durable(s.plan))==s
  except ValueError:return False
class Host:
 def __init__(self,b,xp):self.book=b;self.state=n.Snapshot(xp,(),tuple([None]*41),0,U(3));self.tick=0;self.wire=None
 def progress(self,*a):return self.state.progress
 def current_wear(self,*a):return self.state.wear
 def snapshot(self,*a):return self.state
 def fresh_enrollment_authorized(self,*a):return True
 def verified_source_scope(self,*a):return True
 def native_hit(self,*a):return self.hit_event
 def exclusive_started(self,*a):return True
 def exact_native_gather_source(self,*a):return True
 def exact_native_service_custody(self,*a):return True
 def exact_wear_started(self,*a):return True
 def native_wear_saved_tick(self,*a):return self.tick
 def native_wear_wire(self,*a):return self.wire
 def native_wear_same_file_frozen(self,*a):return True
 def hit(self,owner,tick):
  site=self.book.sites['reedlock_bank'];marker=U(90);event=n.event_id(owner,marker,site.pool,tick)
  self.hit_event=n.Hit(event,owner,self.state.progress.world,self.state.session,GEOMETRY,site.alias,site.pool,marker,self.state.wear[0].serial,tick,site.source,site.origin,0,True,True,True,True);return event
class Test(unittest.TestCase):
 def test_node_due_released_only_after_both_and_repair_mirror_not_stale(self):
  owner,world,session,deploy,serial=map(U,(1,2,3,4,5));td=tool_digest('owrh_uses2');source='9d5a497ead711822fd97db3e476e9f688262e89792f639d1ab10f3eed9875d92'
  b=object.__new__(Book);b.source={'stormfern_fiber':(1,5,500,source)}
  nb=object.__new__(n.Book);nb.xp=b;nb.sites={'reedlock_bank':n.Site('reedlock_bank','stormfern_bank',1,'stormfern_fiber','owrh_uses2',500,'a'*64,'b'*64)}
  # Other pools only provide the exact cardinality of detached display fixture.
  for i in range(8):nb.sites['test'+str(i)]=n.Site('test'+str(i),'test'+str(i),1,'stormfern_fiber','owrh_uses2',500,'a'*64,'b'*64)
  host=Host(nb,Progress(owner,world,GEOMETRY,0,None,(0,0,0)));fh=FH();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};gk=b'g'*32;sk=b's'*32;co=b'c'*32
  with TemporaryDirectory() as tmp:
   fp=Path(tmp)/'f';wp=Path(tmp)/'w';np=Path(tmp)/'n';f=OwnerFenceJournal(fp,world,deploy,keys,co,fh);w=Journal(wp,b,f,gk,sk,create=True);nodes=Nodes(np,nb,w,create=True);fh.wear=w;fh.nodes=nodes;hhost=HostAdapter(nodes,host)
   revision=0
   try:
    w.enroll(host,owner)
    def trans(t,afterCells,*,native_node=False):
     nonlocal revision,nodes,hhost
     revision+=1;tick=t.tick();scope=SharedPlan(world,deploy,owner,session,t.nonce(),t.lane(),revision,tick,tick+70,h(canon(asdict(t))))
     w.prepare(hhost,scope,service=t.service)
     tag=digest(keys[scope.lane],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,tick);f.start(scope,tag,tick)
     if native_node:nodes.start_joint(hhost,scope)
     w.start(hhost,scope);host.state=n.Snapshot(t.after.xp,t.after.wear,afterCells,0,session);host.tick=tick+1
     d=body(t,scope,host.tick);d['nativeFileSha']=h(canon(asdict(t))+b'fixture');raw=canon(d);host.wire=Wire(raw,digest(gk if t.gather else sk,DOMAIN+raw,'sha256'))
     s=w.recover(hhost,scope);st=digest(keys[scope.lane],FENCE+b'SETTLE\0'+canonical(s.body()),'sha256')
     if native_node:
      self.assertEqual(nodes.availability('stormfern_bank',host.tick),(0,False))
      with self.assertRaises(ValueError):f.settle(s,st)
      nodes.close();nodes=Nodes(np,nb,w);fh.nodes=nodes;hhost=HostAdapter(nodes,host)
      self.assertEqual(nodes.recover_joint(scope),s);self.assertEqual(nodes.durable_join(scope),s)
      self.assertEqual(nodes.recover_joint(scope),s)
     self.assertEqual(f.settle(s,st),'settled');return s
    cells=list(host.state.cells);cells[0]=n.Cell(td,1,None,None)
    q=Service(U(20),owner,world,session,'zapdos',100,'ISSUE_STARTER','owrh_uses2',0,0,serial,'e'*64,None,0,False,'a'*64,'b'*64,ISSUER)
    trans(service_plan(w.current(owner),q),tuple(cells))
    def gather(tick):
     self.assertIsNone(nodes.submit(hhost,owner,host.hit(owner,tick)));self.assertIsNone(nodes.submit(hhost,owner,host.hit(owner,tick+10)));i=nodes.submit(hhost,owner,host.hit(owner,tick+20))
     self.assertEqual(i.paid.grade,3);paid=nodes.projected_paid(owner,i.hit.event);t=gather_plan(b,w.current(owner),paid);trans(t,i.afterCells,native_node=True)
     self.assertEqual(nodes.availability('stormfern_bank',tick+519),(3,False));self.assertEqual(nodes.availability('stormfern_bank',tick+520),(1,False))
    gather(200);gather(800);gather(1400)
    self.assertEqual(w.current(owner).wear[0].uses,3)
    q=Service(U(30),owner,world,session,'zapdos',1500,'FIRST_SERVICE','owrh_uses2',0,40,serial,'e'*64,'stormfern_wrap',1,False,'a'*64,'c'*64,STARTER)
    trans(service_plan(w.current(owner),q),host.state.cells);self.assertEqual(nodes.owner(owner)[1][0].uses,11)
    gather(2000);self.assertEqual(w.current(owner).wear[0].uses,8);self.assertEqual(w.levels(owner)[0],(0,20,0))
    self.assertEqual(nodes.db.execute('SELECT count(*) FROM owners').fetchone()[0],0)
   finally:nodes.close();w.close();f.close()
if __name__=='__main__':unittest.main()
