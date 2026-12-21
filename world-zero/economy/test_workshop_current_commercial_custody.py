"""Exact current Workshop consumes only same-stage commercial proof; OFF fixtures."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
import test_workshop_native_cas as f
import workshop_native_cas as w
import workshop_native_journal as j
from iceglass_commercial_miner import Refused,GEOMETRY,REGION,BENCH,STANCE,SHELF_REGION,SHELF_GEOMETRY,Journal
import iceglass_native_commit as native
from test_iceglass_current_stage import CurrentNativeDouble
from test_iceglass_commercial_miner import uid
class CurrentCustody(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.Workshop.setUpClass();cls.old=f.Workshop.book
    paths=[os.getenv(k) for k in ('ORIGINS_WORKSHOP_GRAPH','ORIGINS_ICEGLASS_PHYSICAL_SHELF')]
    if not all(paths):raise unittest.SkipTest('exact physical shelf/graph required')
    cls.geometry=Path(paths[1]).read_bytes();cls.book=w.Book(Path(paths[0]).read_bytes(),f.Workshop.workshop,physical_geometry=cls.geometry)
 def stage_credit(self,grade):
    with TemporaryDirectory() as d:
      h=CurrentNativeDouble(f.OWNER,f.WORLD,uid(),10)
      h.p=replace(h.p,session=f.SESSION);h.i=replace(h.i,session=f.SESSION);h.slots=replace(h.slots,session=f.SESSION)
      h.s=replace(h.s,geometry=SHELF_GEOMETRY,region=SHELF_REGION);earned=h.p
      J=Journal(Path(d)/'native',f.WORLD,create=True,current_geometry=self.geometry)
      issue=J.issue(h,f.OWNER,uid(),0);native.invoke(J,h,f.OWNER);h.accept(issue)
      for start in (20,840):
        self.assertIsNone(J.strike(h,h.hit(start)));self.assertIsNone(J.strike(h,h.hit(start+10)));harvest=J.strike(h,h.hit(start+20))
        native.invoke(J,h,f.OWNER);h.accept(harvest)
      h.at(870,BENCH);smelt=J.forge(h,f.OWNER,uid(),'smelt',grade);native.invoke(J,h,f.OWNER);h.accept(smelt)
      credit=w.current_credit_from_journal(J,issue.nonce,smelt.nonce,earned)
      raw=J.current_receipt(smelt.nonce)
      with J.tx():J.db.execute('UPDATE current_native_receipts SET payload=? WHERE nonce=?',(raw.replace(SHELF_GEOMETRY,GEOMETRY),smelt.nonce))
      with self.assertRaises(Refused):J.current_receipt(smelt.nonce)
      J.close();return credit
 def test_no_old_or_future_commercial_provenance(self):
    c=[None]*41;c[0]=f.cell(self.book,'frostpine_timber',3,1);c[1]=f.cell(self.book,'frostiron_ingot',3,1);s=f.snapshot(c,replace(f.Z,practice=(3,)*9));r=f.request('frostiron_brace',3,tick=900);credit=self.stage_credit(3)
    for bad in (f.credit(3),replace(credit,geometry=GEOMETRY,region=REGION),replace(credit,geometry=w.LEGACY_STAGE),replace(credit,geometry='a'*64),replace(credit,qualification_pack='b'*64),replace(credit,issuer_native_payload=None),replace(credit,smelt_native_payload=credit.smelt_native_payload.replace(SHELF_GEOMETRY,GEOMETRY))):
      with self.assertRaises(Refused):w.plan(self.book,r,s,f.eligibility(self.book,r,s,bad))
    self.assertEqual(w.plan(self.book,r,s,f.eligibility(self.book,r,s,credit)).credit_nonce,credit.smelt.order.nonce)
    with self.assertRaises(Refused):w.plan(self.old,r,s,f.eligibility(self.old,r,s,credit))
 def test_journal_stage_isolation(self):
    with TemporaryDirectory() as d:
      p=Path(d)/'ledger';s=f.snapshot([None]*41);host=f.SyntheticFileHost(Path(d)/'native',self.book,s);J=j.Journal(p,f.WORLD,self.book,create=True);J.enroll_fresh(host,f.OWNER);J.close()
      with self.assertRaises(Refused):j.Journal(p,f.WORLD,self.old)
      J=j.Journal(p,f.WORLD,self.book);J.close()
