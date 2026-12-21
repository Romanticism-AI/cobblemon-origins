"""Additional exact Stormfern service candidate without repinning current input bridge."""
from dataclasses import replace
from pathlib import Path
import os,unittest
import field_use_native_cas as x
import workshop_native_cas as w
import test_field_use_native_cas as f
import test_workshop_native_cas as fx
from iceglass_commercial_miner import Refused
class StormfernService(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.FieldUse.setUpClass();old=f.FieldUse.book;outer=w.read(Path(os.environ['ORIGINS_WORKSHOP_CAS_REVIEW']).read_bytes(),w.REVIEW);cls.book=x.Book(old.book,outer['REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip'],stormfern=outer['REVIEW_ONLY/ORIGINS-Canonical-Stormfern-OFF.zip'])
 def test_exact39_wear_states_service_proof(self):
    t=f.FieldUse();t.book=self.book
    for q in (1,2,3):
      for u in range(13):
        req,s,e=t.fixture('stormfern_wrap',q,u)
        with self.assertRaises(Refused):x.plan(self.book,req,s,e)
        e=replace(e,stormfern_service_verified=True,stormfern_service_sha=self.book.stormfern_service_sha)
        if u+6+2*q<=12:
          p=x.plan(self.book,req,s,e);self.assertEqual(p.after.wear[0].uses,u+6+2*q);self.assertEqual(p.after.inventory.cells[40].count,1);self.assertEqual(p.after.inventory.progress,s.inventory.progress)
        else:
          with self.assertRaises(Refused):x.plan(self.book,req,s,e)

 def test_shared_windfold_origin_cannot_reset_regrowth(self):
    from tempfile import TemporaryDirectory
    import field_gather_wear as g,native_gather_node_journal as n,field_use_native_journal as field
    from test_native_gather_node_journal import Host
    z=w.read(Path(os.environ['ORIGINS_WORKSHOP_CAS_REVIEW']).read_bytes(),w.REVIEW)
    book=g.Book(self.book,z['REVIEW_ONLY/ORIGINS-Canonical-Frostpine-OFF.zip'],z['REVIEW_ONLY/ORIGINS-Canonical-Blackglass-Copper-OFF.zip'],stormfern=z['REVIEW_ONLY/ORIGINS-Canonical-Stormfern-OFF.zip'])
    t=f.FieldUse();t.book=self.book;r,s,e=t.fixture('stormfern_wrap',3,6);site=book.sites['stormfern_bank']
    h=Host(s,site)
    original=h.commit_gather_once
    def commit(p):
      original(p);h.proof=replace(h.proof,origin=p.hit.origin,leave_count=p.hit.leave_count)
    h.commit_gather_once=commit
    def hit(tick,origin,leave=0,marker=fx.U(79)):
      h.h=n.Hit(n.native_event_id(w.SHELF_GEOMETRY,fx.OWNER,marker,site.key,tick),fx.OWNER,fx.WORLD,fx.SESSION,w.SHELF_GEOMETRY,site.key,marker,s.wear[0].serial,tick,site.source_sha,True,True,True,True,origin,leave)
      return h.h.event
    with TemporaryDirectory() as d:
      p=Path(d);F=field.Journal(p/'field',fx.WORLD,self.book,create=True);F.enroll(h,fx.OWNER);J=n.Journal(p/'nodes',fx.WORLD,book,create=True)
      self.assertIsNone(J.submit(h,fx.OWNER,hit(10,2,3)))
      with self.assertRaises(Refused):J.submit(h,fx.OWNER,hit(20,1,0,fx.U(80)))
      with self.assertRaises(Refused):J.submit(h,fx.OWNER,hit(20,2,4))
      self.assertIsNone(J.submit(h,fx.OWNER,hit(20,2,3)))
      plan=J.submit(h,fx.OWNER,hit(30,2,3));self.assertEqual((plan.grade,plan.after_due),(3,530))
      J.invoke(h,F,plan.hit.event)
      with self.assertRaises(Refused):J.submit(h,fx.OWNER,hit(529,1,0,fx.U(80)))
      self.assertIsNone(J.submit(h,fx.OWNER,hit(530,1,0,fx.U(80))))
      J.close();F.close()
