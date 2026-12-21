"""Synthetic current gather callback/lease state, no native player mutation."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
import native_gather_node_journal as n,field_gather_wear as g,field_use_native_journal as fj
import workshop_native_cas as w
import test_field_use_native_cas as f
from test_workshop_native_cas import OWNER,WORLD,SESSION,U
from iceglass_commercial_miner import Refused
class Host:
 def __init__(self,s,site):self.s=s;self.site=site;self.h=None;self.calls=0;self.proof=None;self.mode=None
 def snapshot(self,owner):return self.s
 def fresh_enrollment_authorized(self,owner,s):return True
 def native_hit(self,owner,event):return self.h
 def verified_hit_scope(self,h,s):return True
 def native_gather_commit_authorized(self,p):return True
 def commit_gather_once(self,p):
    self.calls+=1
    if self.mode=='before':raise RuntimeError('before')
    self.s=p.after;h=p.hit;self.proof=g.Receipt(h.event,h.owner,h.world,h.session,h.stage,h.site,p.grade,h.tick,p.before_due,p.after_due,p.slot,h.source_sha,p.before,p.after,'f'*64,True,True,True,True,True)
    if self.mode=='after':raise RuntimeError('after')
 def saved_gather(self,p):return self.proof
 def hit(self,tick,event,owner=OWNER):
    self.h=n.Hit(n.native_event_id(w.SHELF_GEOMETRY,owner,U(79),self.site.key,tick),owner,WORLD,SESSION,w.SHELF_GEOMETRY,self.site.key,U(79),self.s.wear[0].serial,tick,self.site.source_sha,True,True,True,True);return self.h
class NativeGather(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.FieldUse.setUpClass();cls.field=f.FieldUse.book
    z=w.read(Path(os.environ['ORIGINS_WORKSHOP_CAS_REVIEW']).read_bytes(),w.REVIEW)
    cls.book=g.Book(cls.field,z['REVIEW_ONLY/ORIGINS-Canonical-Frostpine-OFF.zip'],z['REVIEW_ONLY/ORIGINS-Canonical-Blackglass-Copper-OFF.zip'])
 def test_q3_shared_lease_cooldown_and_restart(self):
    t=f.FieldUse();t.book=self.field;r,s,e=t.fixture('cistern_fitting',3,6);site=self.book.sites['basalt_shoulder'];h=Host(s,site)
    with TemporaryDirectory() as d:
      p=Path(d);F=fj.Journal(p/'field',WORLD,self.field,create=True);F.enroll(h,OWNER);J=n.Journal(p/'node',WORLD,self.book,create=True)
      h.hit(10,U(30));self.assertIsNone(J.submit(h,OWNER,h.h.event))
      h.hit(15,U(31))
      with self.assertRaises(Refused):J.submit(h,OWNER,h.h.event)
      h.hit(20,U(32));self.assertIsNone(J.submit(h,OWNER,h.h.event))
      h.hit(30,U(33));intent=J.submit(h,OWNER,h.h.event);self.assertEqual(intent.grade,3);self.assertEqual(intent.after.wear[0].uses,3);self.assertEqual(intent.after_due,730)
      h.mode='after'
      with self.assertRaises(RuntimeError):J.invoke(h,F,intent.hit.event)
      J.close();J=n.Journal(p/'node',WORLD,self.book);self.assertEqual(J.recover(h,F,intent.hit.event),intent);self.assertEqual(J.recover(h,F,intent.hit.event),intent);self.assertEqual(h.calls,1)
      h.hit(729,U(34))
      with self.assertRaises(Refused):J.submit(h,OWNER,h.h.event)
      h.hit(730,U(35));self.assertIsNone(J.submit(h,OWNER,h.h.event));J.close();F.close()
