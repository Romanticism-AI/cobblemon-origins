"""Actual native-source constructor, real SQLite clay/wear/XP shared HARVEST fixture."""
from corrected_lockbank_paid import *
from corrected_lockbank_source import PITH,WOODLAND
from corrected_lockbank_marker_journal import NATIVE,saved,seal
from corrected_owner_fence import LANES,DOMAIN as FENCE
from tempfile import TemporaryDirectory
import unittest
U=lambda i:str(UUID(int=i))
def wire(schema,fields,key):
 raw=canonical(fields);return Wire(raw,digest(key,(schema+'\0').encode()+raw,'sha256'))
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 def actual_current_corrected_lockbank_hit(self,*a):return True
 def native_corrected_lockbank_inventory(self,*a):return self.cells
 def exact_current_corrected_paid_pick_and_practical(self,*a):return self.head
 def exact_current_corrected_pick_issuer_and_discovery(self,*a):return True
 def exact_corrected_lockbank_frozen(self,*a):return True
 def native_corrected_lockbank_saved_tick(self,*a):return self.tick
 def native_corrected_lockbank_wire(self,*a):return self.wire
 def exact_corrected_lockbank_same_file_frozen(self,*a):return True
 def corrected_marker_activation_and_shape(self,*a):return True
 def exact_marker_absent(self,*a):return True
 def exact_marker_live(self,*a):return True
 def exact_marker_saved_entity(self,*a):return True
class Test(unittest.TestCase):
 def test_shared_exact_quality_and_four_tool_cycles(self):
  book=Book(WOODLAND,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes())
  o,w,d,s,m,serial=map(U,(1,2,3,4,5,6));host=Host();fh=FH();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};hk,nk=b'h'*32,b'n'*32;host.head=Head(o,serial,'a'*64,'b'*64,'c'*64,12)
  with TemporaryDirectory() as tmp:
   f=OwnerFenceJournal(Path(tmp)/'f',w,d,book.sources.stage,book.sources.geometry,book.sources.packset,keys,b'v'*32,fh);p=Path(tmp)/'clay';ms=MarkerSeat(w,d,book.sources.stage,book.sources.geometry,book.sources.packset,'e'*64,book.identity,m,U(50),1,100,180);mj=MarkerJournal(Path(tmp)/'marker',book,w,d,'e'*64,b'k'*32,b'z'*32,create=True);mt=seal(ms,b'k'*32);mj.prepare(host,ms,mt);mj.claim(host,ms,mt,100);mj.observe(host,ms,mt,101);mr=canonical(saved(ms,101,'f'*64,'e'*64));mp=mj.recover(host,ms,mt,mr,digest(b'z'*32,(NATIVE+'\0').encode()+mr,'sha256'));j=Journal(p,book,f,mj,ms,hk,nk,create=True);fh.ledger=j
   try:
    j.enroll(host,o)
    for i in range(1,5):
     q0=j.current(o);cells=[Cell('f'*64,1,None,None)]*41;cells[7]=Cell(fingerprint(tool_text(o,serial,q0.uses)),1,None,None);cells[17]=None;host.cells=tuple(cells)
     def hit(tick):
      q=Hit(book.sources.stage,book.sources.geometry,book.sources.packset,book.identity,mp,o,w,d,s,m,serial,U(99),tick,0,3,7,q0.uses,cells[7].digest,q0.issuer,q0.discovery,q0.practical);return replace(q,event=event_id(q))
     for t in (i*800,i*800+9):
      q=hit(t);j.observe(host,q,wire(HIT,q.fields(),hk))
     q=hit(i*800+18);hw=wire(HIT,q.fields(),hk);t=j.preview(host,q,hw);self.assertEqual(t.grade,3);self.assertEqual(t.slot,17);self.assertEqual(t.afterHead.uses,q0.uses-3);self.assertEqual(t.afterCells[17],Cell(fingerprint(clay_text(3)),1,None,None))
     old=j.xp(o);scope=Plan(book.sources.stage,book.sources.geometry,book.sources.packset,w,d,o,s,q.event,'HARVEST',i,q.tick,q.tick+60,h(canonical(asdict(t))));j.observe(host,q,hw,scope);tag=digest(keys['HARVEST'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,q.tick);f.start(scope,tag,q.tick);j.start(host,scope);host.cells=t.afterCells;host.tick=q.tick+1;doc=fields(t,scope,host.tick);doc['nativeFileSha']=h(canonical(asdict(t))+b'fixture');host.wire=wire(WIRE,doc,nk);v=j.recover(host,scope);self.assertEqual(j.xp(o),old)
     j.close();j=Journal(p,book,f,mj,ms,hk,nk);fh.ledger=j;self.assertEqual(j.recover(host,scope),v);tag=digest(keys['HARVEST'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled');j.release(scope)
    self.assertEqual(j.current(o).uses,0);self.assertEqual(j.xp(o),24)
    q=replace(q,tick=5000,uses=0,tool_digest=fingerprint(tool_text(o,serial,0)));q=replace(q,event=event_id(q))
    with self.assertRaises(ValueError):j.observe(host,q,wire(HIT,q.fields(),hk))
   finally:j.close();f.close();mj.close()
if __name__=='__main__':unittest.main()
