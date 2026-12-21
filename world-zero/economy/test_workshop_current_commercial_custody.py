"""Exact current Workshop consumes only same-stage commercial proof; OFF fixtures."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
import test_workshop_native_cas as f
import workshop_native_cas as w
import workshop_native_journal as j
from iceglass_commercial_miner import Refused,GEOMETRY,REGION
class CurrentCustody(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.Workshop.setUpClass();cls.old=f.Workshop.book
    paths=[os.getenv(k) for k in ('ORIGINS_WORKSHOP_GRAPH','ORIGINS_ICEGLASS_PHYSICAL_SHELF')]
    if not all(paths):raise unittest.SkipTest('exact physical shelf/graph required')
    cls.book=w.Book(Path(paths[0]).read_bytes(),f.Workshop.workshop,physical_geometry=Path(paths[1]).read_bytes())
 def stage_credit(self,grade):
    return replace(f.credit(grade),geometry=w.SHELF_GEOMETRY,region=w.SHELF_REGION,qualification_pack=w.CURRENT_QUALIFICATION,commercial_pack=w.CURRENT_COMMERCIAL)
 def test_no_old_or_future_commercial_provenance(self):
    c=[None]*41;c[0]=f.cell(self.book,'frostpine_timber',3,1);c[1]=f.cell(self.book,'frostiron_ingot',3,1);s=f.snapshot(c,replace(f.Z,practice=(3,)*9));r=f.request('frostiron_brace',3);credit=self.stage_credit(3)
    for bad in (f.credit(3),replace(credit,geometry=GEOMETRY,region=REGION),replace(credit,geometry=w.LEGACY_STAGE),replace(credit,geometry='a'*64),replace(credit,qualification_pack='b'*64)):
      with self.assertRaises(Refused):w.plan(self.book,r,s,f.eligibility(self.book,r,s,bad))
    self.assertEqual(w.plan(self.book,r,s,f.eligibility(self.book,r,s,credit)).credit_nonce,credit.smelt.order.nonce)
    with self.assertRaises(Refused):w.plan(self.old,r,s,f.eligibility(self.old,r,s,credit))
 def test_journal_stage_isolation(self):
    with TemporaryDirectory() as d:
      p=Path(d)/'ledger';s=f.snapshot([None]*41);host=f.SyntheticFileHost(Path(d)/'native',self.book,s);J=j.Journal(p,f.WORLD,self.book,create=True);J.enroll_fresh(host,f.OWNER);J.close()
      with self.assertRaises(Refused):j.Journal(p,f.WORLD,self.old)
      J=j.Journal(p,f.WORLD,self.book);J.close()
