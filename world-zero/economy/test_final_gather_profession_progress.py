from dataclasses import replace
from pathlib import Path
from uuid import UUID
import os,unittest
from final_gather_profession_progress import *
class GatherXpTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=os.getenv('ORIGINS_FINAL_PROVIDER_PACKSET')
  if not p:raise unittest.SkipTest('exact final 33 packset required')
  cls.book=Book(Path(p).read_bytes())
 def fixture(self,material,xp=(0,0,0)):
  u=lambda n:str(UUID(int=n));i,amount,renew,source=self.book.source[material];progress=Progress(u(1),u(2),GEOMETRY,0,None,xp);key=('owze_dur','owrh_uses2','owrh_uses3')[i];wear=Wear(key,u(1),u(2),u(5),'d'*64,'e'*64,3);p=PaidGather(u(4),u(1),u(2),u(3),GEOMETRY,material,2,100,0,100+renew,3,0,0,1,u(5),'d'*64,'a'*64,'b'*64,source,True,True,True,(wear,),(replace(wear,uses=0),));return progress,p
 def test_all_source_exact_clamps_and_levels(self):
  for material,(i,amount,renew,source) in self.book.source.items():
   for xp in range(721):
    before=[0]*3;before[i]=xp;s,p=self.fixture(material,tuple(before));r=plan(self.book,p,s);expected=before.copy();expected[i]=min(xp+amount,720);self.assertEqual(r.after.xp,tuple(expected));self.assertEqual(r.after.revision,1);self.assertEqual(r.after.last_event,p.event);self.assertEqual(level(r.after.xp[i]),sum(r.after.xp[i]>=v for v in CURVE))
 def test_grade_not_xp_multiplier_and_refusals(self):
  for material in self.book.source:
   s,p=self.fixture(material);expected=plan(self.book,p,s).after
   for q in (1,2,3):self.assertEqual(plan(self.book,replace(p,grade=q),s).after,expected)
   for bad in (replace(p,stage='a'*64),replace(p,shared_stock_started=False),replace(p,independent_native_final_hit=False),replace(p,exclusive_player_freeze=False),replace(p,wear_after=1),replace(p,source_sha='f'*64),replace(p,after_due=100),replace(p,inventory_after=p.inventory_before)):
    with self.assertRaises(ValueError):plan(self.book,bad,s)
   with self.assertRaises(ValueError):plan(self.book,p,expected)
if __name__=='__main__':unittest.main()
