"""Real private SQLite reserve/first-paid receipt continuity; synthetic native source."""
from stage33_alchemy_paid import *
from corrected_owner_fence import LANES,DOMAIN as FENCE,CorrectedOwnerFenceJournal,Plan as SharedPlan
from corrected_alchemy_paid import CorrectedAlchemyJournal,fields,verify,intent,DOMAIN
from corrected_profession_sources import CorrectedSources,WOODLAND,PITH,GEOMETRY
from uuid import UUID
from tempfile import TemporaryDirectory
import unittest
U=lambda i:str(UUID(int=i))
def source_book():
 return CorrectedSources(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())

class FenceHost:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 frozen=True
 def snapshot(self,*a):return self.b
 def corrected_fresh_alchemy_enrollment(self,*a):return True
 def exact_corrected_alchemy_gate(self,*a):return True
 def exact_corrected_alchemy_frozen(self,*a):return self.frozen
 def native_corrected_alchemy_tick(self,*a):return self.tick
 def native_corrected_alchemy_wire(self,*a):return self.wire
 def exact_corrected_alchemy_same_file_frozen(self,*a):return self.frozen
class Test(unittest.TestCase):
 def test_source_reserves_q2_unlock_and_restart(self):
  book=source_book();o,w,s,d=map(U,(1,2,3,4));host=Host();fh=FenceHost();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};key=b'n'*32
  host.b=Snapshot(o,w,s,0,None,4,(None,)*41,Progress())
  with TemporaryDirectory() as tmp:
   f=CorrectedOwnerFenceJournal(Path(tmp)/'f',w,d,book.stage,book.geometry,book.packset,keys,b'v'*32,fh);p=Path(tmp)/'alchemy';j=CorrectedAlchemyJournal(p,book,f,key,create=True);fh.ledger=j
   try:
    j.enroll(host,o)
    def request(i,realm,q):
     r=Request(o,w,s,U(10+i),i*100,realm,q);v=book.alchemy.recipes[realm,q];g=Gate(r,'b'*64,'c'*64,'d'*64,True,True,True)
     cells=[Cell('a'*64,1,None,None)]*41;cells[17]=None;cells[0]=Cell(v.raw,v.raw_cost+v.raw_reserve,None,None);cells[1]=Cell(commodity(v.material,v.material_grade),1,v.material,v.material_grade);cells[40]=Cell(commodity(v.material,3),v.material_reserve,v.material,3);host.b=replace(host.b,cells=tuple(cells));return r,v,g
    r,v,g=request(1,1,2)
    with self.assertRaises(ValueError):project(book.alchemy,r,host.b,g)
    for i,(realm,q) in enumerate([(1,1),(1,1),(1,2),(3,2),(3,2)],1):
     r,v,g=request(i,realm,q);t=project(book.alchemy,r,host.b,g);self.assertEqual(t.after.cells[0].count,v.raw_reserve);self.assertEqual(t.after.cells[40],t.before.cells[40]);self.assertEqual(t.after.cells[17],Cell(v.output,1,None,None));self.assertEqual(t.debits,((0,v.raw_cost),(1,1)))
     bad=list(host.b.cells);bad[0]=replace(bad[0],count=bad[0].count-1)
     with self.assertRaises(ValueError):project(book.alchemy,r,replace(host.b,cells=tuple(bad)),g)
     bad=list(host.b.cells);bad[40]=replace(bad[40],count=bad[40].count-1)
     with self.assertRaises(ValueError):project(book.alchemy,r,replace(host.b,cells=tuple(bad)),g)
     scope=SharedPlan(book.stage,book.geometry,book.packset,w,d,o,s,r.nonce,'ALCHEMY',i,r.tick,r.tick+60,intent(book,t));j.prepare(host,r,scope,g);tag=digest(keys['ALCHEMY'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,r.tick);f.start(scope,tag,r.tick);j.start(host,scope);old=j.level(o);host.b=t.after;host.tick=r.tick+1;m=fields(book,t,scope,host.tick);m['nativeFileSha']=h(payload(t)+b'synthetic fixture');raw=canonical(m);host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'));v=j.recover(host,scope);self.assertEqual(j.level(o),old);j.close();j=CorrectedAlchemyJournal(p,book,f,key);fh.ledger=j;self.assertEqual(j.recover(host,scope),v);st=digest(keys['ALCHEMY'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,st),'settled')
    self.assertEqual(j.level(o),(51,3,(3,0,0)))
   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
