"""Real SQLite Fishing XP/stock correlation, actual immutable source if supplied."""
from corrected_fishing_paid import *
from corrected_owner_fence import LANES,DOMAIN as FENCE
from uuid import UUID
from tempfile import TemporaryDirectory
import unittest
U=lambda i:str(UUID(int=i))
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 frozen=True
 def snapshot(self,*a):return self.b
 def fresh_enrollment_authorized(self,*a):return True
 def exact_ready_and_reserved_site(self,*a):return True
 def exact_fishing_frozen(self,*a):return self.frozen
 def actual_spawn_and_entity_save_settled(self,*a):return True
 def actual_known_empty_site_settled(self,*a):return True
 def native_fishing_save_tick(self,*a):return self.tick
 def native_fishing_xp_wire(self,*a):return self.wire
 def actual_fishing_same_file_frozen(self,*a):return self.frozen
def signed(schema,fields,key):
 raw=canonical(fields);return Wire(raw,digest(key,(schema+'\0').encode()+raw,'sha256'))
class Test(unittest.TestCase):
 def test_exact_spawn_and_entity_save_before_xp_and_known_empty(self):
  book=Book(STAGE,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes());self.assertEqual(book.source,PHYSICAL);self.assertEqual(len(book.guards),49)
  o,w,s,d=map(U,(1,2,3,4));host=Host();fh=FH();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};native=(b'r'*32,b's'*32,b'e'*32,b'c'*32,b'x'*32);cells=[Cell('f'*64,1,None,None)]*41;rod='a'*64;cells[7]=Cell(rod,1,None,None);host.b=Snapshot(o,w,s,0,None,7,tuple(cells),Progress())
  with TemporaryDirectory() as tmp:
   f=OwnerFenceJournal(Path(tmp)/'f',w,d,STAGE,GEOMETRY,PACKSET,keys,b'v'*32,fh);p=Path(tmp)/'fish';j=Journal(p,book,f,*native,create=True);fh.ledger=j
   try:
    j.enroll(host,o)
    for i in range(1,5):
     tick=i*800;r=Ready(o,w,d,s,U(10+i),U(20+i),tick,100+i,rod,'b'*64,'c'*64);rw=signed(READY,r.fields(),native[0]);ord=order(book,r,host.b,rw,native[0]);scope=Plan(STAGE,GEOMETRY,PACKSET,w,d,o,s,r.nonce,'FISHING',i,tick,tick+60,h(canonical(asdict(ord))));j.prepare(host,r,scope,rw);tag=digest(keys['FISHING'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,tick);f.start(scope,tag,tick);j.start(host,scope);old=j.level(o)
     with self.assertRaises(ValueError):j.recover(host,scope) # ready/reel alone no progress
     if i==2:
      e=Empty(o,w,d,s,r.nonce,r.bobber,ord.ready_sha,r.lease_sha,tick+1,r.callback_tick+1,True,True,True,'d'*64);ew=signed(EMPTY,e.fields(),native[3]);bad=replace(e,definitely_no_live_specimen=False)
      with self.assertRaises(ValueError):j.attach(host,scope,empty=bad,empty_wire=signed(EMPTY,bad.fields(),native[3]))
      outcome=j.attach(host,scope,empty=e,empty_wire=ew);self.assertEqual(outcome.award,0)
     else:
      sp=Spawn(o,w,d,s,r.nonce,r.bobber,ord.ready_sha,r.lease_sha,U(30+i),U(40+i),tick+1,r.callback_tick+1,True,True);sw=signed(SPAWN,sp.fields(),native[1]);es=EntitySave(o,w,d,s,r.nonce,r.bobber,sp.entity,sp.pokemon,h(sw.raw),tick+2,'e'*64,'f'*64,True);ew=signed(ENTITY,es.fields(),native[2]);bad=replace(es,pokemon=U(99))
      with self.assertRaises(ValueError):j.attach(host,scope,sp,bad,sw,signed(ENTITY,bad.fields(),native[2]))
      wrong=replace(sp,callback_tick=sp.callback_tick+5);ww=signed(SPAWN,wrong.fields(),native[1]);we=replace(es,spawn_sha=h(ww.raw))
      with self.assertRaises(ValueError):j.attach(host,scope,wrong,we,ww,signed(ENTITY,we.fields(),native[2]))
      bad=replace(es,presence_verified=False)
      with self.assertRaises(ValueError):j.attach(host,scope,sp,bad,sw,signed(ENTITY,bad.fields(),native[2]))
      outcome=j.attach(host,scope,sp,es,sw,ew);self.assertEqual(outcome.award,8)
     self.assertEqual(outcome.after.cells,ord.before.cells);self.assertEqual(j.level(o),old)
     host.b=outcome.after;host.tick=tick+3;m=fields(outcome,scope,host.tick);m['nativeFileSha']=h(canonical(asdict(outcome))+b'fixture');host.wire=signed(WIRE,m,native[4]);v=j.recover(host,scope);self.assertEqual(j.level(o),old)
     j.close();j=Journal(p,book,f,*native);fh.ledger=j;self.assertEqual(j.recover(host,scope),v);tag=digest(keys['FISHING'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled')
     self.assertEqual(j.next_due(),tick+3+COOLDOWN)
     early=Ready(o,w,d,s,U(100+i),U(200+i),tick+4,200+i,rod,'b'*64,'c'*64);erw=signed(READY,early.fields(),native[0]);eo=order(book,early,host.b,erw,native[0]);ep=Plan(STAGE,GEOMETRY,PACKSET,w,d,o,s,early.nonce,'FISHING',i+1,early.world_tick,early.world_tick+60,h(canonical(asdict(eo))))
     with self.assertRaises(ValueError):j.prepare(host,early,ep,erw)
    # One global site opportunity; an independently proved expired unstarted
    # reservation releases it, but nonce and bobber stay burned forever.
    tick=j.next_due();r=Ready(o,w,d,s,U(501),U(502),tick,300,rod,'b'*64,'c'*64);rw=signed(READY,r.fields(),native[0]);order0=order(book,r,host.b,rw,native[0]);scope=Plan(STAGE,GEOMETRY,PACKSET,w,d,o,s,r.nonce,'FISHING',5,tick,tick+60,h(canonical(asdict(order0))));j.prepare(host,r,scope,rw)
    with self.assertRaises(ValueError):j.expire_unstarted(scope)
    rival=U(600);rival_session=U(601);prior=host.b;host.b=replace(prior,owner=rival,session=rival_session,revision=0,last_nonce=None,progress=Progress());j.enroll(host,rival)
    rr=Ready(rival,w,d,rival_session,U(602),U(603),tick,301,rod,'b'*64,'c'*64);rrw=signed(READY,rr.fields(),native[0]);ro=order(book,rr,host.b,rrw,native[0]);rs=Plan(STAGE,GEOMETRY,PACKSET,w,d,rival,rival_session,rr.nonce,'FISHING',1,tick,tick+60,h(canonical(asdict(ro))))
    with self.assertRaises(ValueError):j.prepare(host,rr,rs,rrw)
    host.b=prior;tag=digest(keys['FISHING'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,tick);self.assertTrue(f.expire(scope,tick+61));self.assertTrue(j.expire_unstarted(scope));self.assertTrue(j.expire_unstarted(scope))
    with self.assertRaises(ValueError):j.prepare(host,r,scope,rw)
    self.assertEqual(j.next_due(),3803)
    j.db.execute('UPDATE meta SET next_due=0')
    with self.assertRaises(ValueError):j.next_due()
    j.db.execute('UPDATE meta SET next_due=3803')
    self.assertEqual(j.level(o),(24,2,3));self.assertEqual(host.b.cells,tuple(cells))
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
