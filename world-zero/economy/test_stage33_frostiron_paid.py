from stage33_frostiron_paid import *
from stage33_owner_fence import LANES as ALL,DOMAIN as FENCE
from iceglass_slot_plan import digest as fp
from tempfile import TemporaryDirectory
import unittest
U=lambda n:str(UUID(int=n))
def wire(k,fields,key):
 raw=canonical(fields);return Wire(raw,digest(key,(k+'\0').encode()+raw,'sha256'))
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 def exact_commercial_profile_and_native_source(self,*a):return True
 def exact_commercial_slots(self,*a):return self.cells
 def exact_commercial_frozen(self,*a):return True
 def exact_commercial_saved_tick(self,*a):return self.tick
 def exact_commercial_native_wire(self,*a):return self.wire
 def exact_commercial_same_file_frozen(self,*a):return True
class Test(unittest.TestCase):
 def test_conserved_issue_gather_smelt_repair(self):
  paths=os.getenv('ORIGINS_FROSTIRON_GEOMETRY'),os.getenv('ORIGINS_FROSTIRON_FINAL')
  if not all(paths):self.skipTest('exact real commercial providers required')
  book=Book(*(Path(p).read_bytes() for p in paths));o,w,d,s,serial,m=map(U,range(1,7));qual=tuple(str(i)*64 for i in (1,2,3));keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(ALL))};host=Host();fh=FH();hk,nk=b'h'*32,b'n'*32
  with TemporaryDirectory() as tmp:
   f=OwnerFenceJournal(Path(tmp)/'f',w,d,keys,b'v'*32,fh);p=Path(tmp)/'frostiron';j=Journal(p,book,f,hk,nk,create=True);fh.ledger=j
   cells=[None]*41;cells[0]=Cell(fp('{count:1,id:"minecraft:stone"}'),1);host.cells=InventorySlots(o,s,w,0,1,tuple(cells))
   xpM=96;xpS=54;i=0;n=100
   def q(action,tick,grade=1):
    nonlocal n
    n+=1;return Seat(o,w,d,s,U(n),serial,tick,action,grade,m if action=='harvest' else None,0,6,xpM,xpS,qual,'d'*64)
   def settle(q):
    nonlocal j,i,xpM,xpS
    raw=wire(OBS,seat_fields(book,q),hk);t=j.preview(host,q,raw);self.assertIsInstance(t,Proposal);i+=1
    scope=SharedPlan(w,d,o,s,q.nonce,LANES[q.action],i,q.tick,q.tick+60,h(canonical(asdict(t))));j.observe(host,q,raw,scope)
    tag=digest(keys[scope.lane],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,q.tick);f.start(scope,tag,q.tick);j.start(host,scope)
    host.cells=t.projection.after;host.tick=q.tick+1;doc=fields(book,t,scope,host.tick);doc['nativeFileSha']=h(canonical(asdict(t))+b'fixture');host.wire=wire(NATIVE,doc,nk);v=j.recover(host,scope);j.close();j=Journal(p,book,f,hk,nk);fh.ledger=j;self.assertEqual(j.recover(host,scope),v)
    tag=digest(keys[scope.lane],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled');j.release(scope);xpM+=t.minerAward;xpS+=t.smithAward
    return t
   try:
    self.assertEqual(settle(q('issue',100)).after.uses,18)
    for base in (1000,2000):
     for tick in (base,base+9):
      hit=q('harvest',tick);j.observe(host,hit,wire(OBS,seat_fields(book,hit),hk))
     self.assertEqual(settle(q('harvest',base+18)).after.credits[2],1 if base==1000 else 2)
    self.assertEqual(j.current(o).uses,12)
    self.assertEqual(settle(q('smelt',3000,3)).after.credits,(0,0,0,0,0,1))
    self.assertEqual(settle(q('repair',3100,3)).after.uses,18)
    self.assertEqual(j.current(o).credits,(0,)*6);self.assertEqual((xpM,xpS),(114,78));self.assertEqual(j.earned(o),(18,24))
    fake=q('repair',3200,3)
    with self.assertRaises(ValueError):j.preview(host,fake,wire(OBS,seat_fields(book,fake),hk))
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
