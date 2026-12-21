from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
import os,unittest
import final_gather_xp_journal as j
from final_gather_profession_progress import Book,GEOMETRY,Progress,PaidGather,Wear
u=lambda i:str(UUID(int=i))
class Host:
 def __init__(self,book):self.book=book;self.p=Progress(u(1),u(2),GEOMETRY,0,None,(0,0,0));self.intent=None;self.saved=None;self.wear=tuple(sorted((Wear(k,u(1),u(2),u(n),'d'*64,'e'*64,3) for k,n in (('owze_dur',5),('owrh_uses2',6),('owrh_uses3',7))),key=lambda v:v.key))
 def progress(self,owner):return self.p
 def fresh_enrollment_authorized(self,owner,p):return True
 def paid_final_hit(self,owner,event):return self.intent
 def exclusive_started(self,owner,event,before):return True
 def saved_same_file(self,mark):return self.saved
 def exact_still_frozen(self,mark,proof):return True
 def hit(self,nonce,material,t):
  i,amount,renew,source=self.book.source[material];key=('owze_dur','owrh_uses2','owrh_uses3')[i];t0=next(v for v in self.wear if v.key==key);self.intent=PaidGather(u(nonce),u(1),u(2),u(3),GEOMETRY,material,3,t,0,t+renew,t0.uses,t0.uses-3,0,1,t0.serial,t0.native_unit_sha,'a'*64,'b'*64,source,True,True,True,self.wear,tuple(replace(v,uses=t0.uses-3) if v==t0 else v for v in self.wear))
 def settle(self,m):self.saved=j.Saved(m,'c'*64,True,True,True,True);self.wear=m.paid.wear_after_vector
class DurableGatherXp(unittest.TestCase):
 def test_restart_exclusion_and_historical_replay(self):
  p=os.getenv('ORIGINS_FINAL_PROVIDER_PACKSET')
  if not p:self.skipTest('exact final source packset required')
  book=Book(Path(p).read_bytes());host=Host(book)
  with TemporaryDirectory() as tmp:
   path=Path(tmp)/'gather';ledger=j.Journal(path,u(2),book,create=True);ledger.enroll(host,u(1));host.hit(10,'stormfern_fiber',100);first=ledger.begin(host,u(1),u(10));self.assertEqual(first.after.xp,(0,5,0));ledger.close()
   ledger=j.Journal(path,u(2),book);host.hit(11,'frostpine_timber',800)
   with self.assertRaises(ValueError):ledger.begin(host,u(1),u(11))
   with self.assertRaises(ValueError):ledger.recover(host,u(10))
   host.settle(first);host.saved=replace(host.saved,independent_native_marker=False)
   with self.assertRaises(ValueError):ledger.recover(host,u(10))
   host.settle(first);host.p=ledger.recover(host,u(10));self.assertEqual(host.p.xp,(0,5,0));self.assertEqual(ledger.recover(host,u(10)),host.p)
   host.hit(11,'frostpine_timber',800);intent=host.intent;host.intent=replace(intent,wear_before_vector=tuple(v for v in intent.wear_before_vector if v.key!='owrh_uses2'),wear_after_vector=tuple(v for v in intent.wear_after_vector if v.key!='owrh_uses2'))
   with self.assertRaises(ValueError):ledger.begin(host,u(1),u(11))
   host.intent=intent;second=ledger.begin(host,u(1),u(11));self.assertEqual({v.key:v.uses for v in second.paid.wear_after_vector},{'owrh_uses2':0,'owrh_uses3':3,'owze_dur':0});host.settle(second);host.p=ledger.recover(host,u(11));self.assertEqual(host.p.xp,(6,5,0));ledger.close()
   ledger=j.Journal(path,u(2),book);host.hit(10,'blackglass_copper',1500)
   with self.assertRaises(ValueError):ledger.begin(host,u(1),u(10))
   self.assertEqual(ledger.current(u(1)).xp,(6,5,0));self.assertEqual(ledger.recover(host,u(10)).xp,(6,5,0));ledger.close()
if __name__=='__main__':unittest.main()
