from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from dataclasses import replace
import os,unittest
from final_gather_node_coordinator import *
u=lambda n:str(UUID(int=n))
class Host:
 def __init__(self,book):
  self.book=book;self.state={};self.h=None;self.saved=None
  for i in (1,2):
   owner=u(i);world=u(90);wear=Wear('owrh_uses2',owner,world,u(i+10),'a'*64,'b'*64,6);other=Wear('owrh_uses3',owner,world,u(i+20),'c'*64,'d'*64,9);cells=[None]*41;cells[0]=Cell(wear.native_unit_sha,1,None,None);self.state[owner]=Snapshot(Progress(owner,world,GEOMETRY,0,None,(0,0,0)),(wear,other),tuple(cells),0,u(i+40))
 def snapshot(self,owner):return self.state[owner]
 def fresh_authorized(self,owner,s):return True
 def verified_source_scope(self,*a):return True
 def native_hit(self,owner,event):return self.h
 def exclusive_started(self,i):return True
 def saved_same_file(self,m):return self.saved
 def exact_still_frozen(self,*a):return True
 def hit(self,owner,alias,t,marker=50,leaves=0):
  s=self.state[owner];site=self.book.sites[alias];self.h=Hit(event_id(owner,u(marker),site.pool,t),owner,s.progress.world,s.session,GEOMETRY,alias,site.pool,u(marker),s.wear[0].serial,t,site.source,site.origin,leaves,True,True,True,True);return self.h.event
 def settle(self,i,m):self.saved=Saved(m,'f'*64,True,True,True,True);self.state[i.hit.owner]=Snapshot(m.after,m.paid.wear_after_vector,i.afterCells,i.before.selected,i.before.session)
class FinalCoordinatorTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=os.getenv('ORIGINS_FINAL_PROVIDER_PACKSET');s=os.getenv('ORIGINS_NATIVE_STORMFERN_MARKER_CANDIDATE')
  if not p or not s:raise unittest.SkipTest('exact final packset + separate candidate marker required')
  cls.book=Book(Path(p).read_bytes(),Path(s).read_bytes())
 def test_alias_lease_q3_stock_wear_xp_restart(self):
  book=self.book;host=Host(book)
  with TemporaryDirectory() as tmp:
   path=Path(tmp)/'nodes';c=Coordinator(path,u(90),book,create=True);c.enroll(host,u(1));c.enroll(host,u(2));self.assertEqual(c.availability('stormfern_bank',99),(1,False));self.assertIsNone(c.submit(host,u(1),host.hit(u(1),'windfold_bank',100,50,7)));self.assertEqual(c.availability('stormfern_bank',108),(2,True));self.assertEqual(c.display_frame(108)['pools']['stormfern_bank'],{'state':2,'cue':True});self.assertEqual(len(c.display_frame(108)['pools']),9);self.assertEqual(c.availability('stormfern_bank',115),(2,False))
   with self.assertRaises(ValueError):c.submit(host,u(2),host.hit(u(2),'reedlock_bank',106,51))
   with self.assertRaises(ValueError):c.submit(host,u(1),host.hit(u(1),'windfold_bank',105,50,7))
   self.assertIsNone(c.submit(host,u(1),host.hit(u(1),'windfold_bank',110,50,7)));i=c.submit(host,u(1),host.hit(u(1),'windfold_bank',120,50,7));self.assertEqual((i.paid.grade,i.paid.after_due,i.paid.wear_after),(3,620,3));self.assertEqual(c.availability('stormfern_bank',120),(0,False));m=c.start(host,i.hit.event);self.assertEqual(m.after.xp,(0,5,0));c.close()
   c=Coordinator(path,u(90),book)
   with self.assertRaises(ValueError):c.recover(host,i.hit.event)
   with self.assertRaises(ValueError):c.submit(host,u(2),host.hit(u(2),'reedlock_bank',800,51))
   host.settle(i,m);self.assertEqual(c.recover(host,i.hit.event),(m.after,m.paid.wear_after_vector));self.assertEqual(c.recover(host,i.hit.event),(m.after,m.paid.wear_after_vector));self.assertEqual(c.owner(u(1))[0].xp,(0,5,0));self.assertEqual(c.owner(u(1))[1][1].uses,9);self.assertEqual(c.availability('stormfern_bank',619),(3,False));self.assertEqual(c.availability('stormfern_bank',620),(1,False))
   with self.assertRaises(ValueError):c.submit(host,u(2),host.hit(u(2),'reedlock_bank',619,51))
   self.assertIsNone(c.submit(host,u(2),host.hit(u(2),'reedlock_bank',620,51)));c.close()
 def test_full_inventory_refuses_no_spend(self):
  host=Host(self.book);s=host.state[u(1)];full=tuple(s.cells[0] if i==0 else Cell('e'*64,64,None,None) for i in range(41));host.state[u(1)]=replace(s,cells=full)
  with TemporaryDirectory() as tmp:
   c=Coordinator(Path(tmp)/'test',u(90),self.book,create=True);c.enroll(host,u(1));self.assertIsNone(c.submit(host,u(1),host.hit(u(1),'reedlock_shelf',100)));self.assertIsNone(c.submit(host,u(1),host.hit(u(1),'reedlock_shelf',110)));before=c.owner(u(1));
   with self.assertRaises(ValueError):c.submit(host,u(1),host.hit(u(1),'reedlock_shelf',120))
   self.assertEqual(c.owner(u(1)),before);self.assertEqual(c.db.execute('SELECT due,hits FROM nodes WHERE pool="stormfern_shelf"').fetchone(),(0,2));self.assertEqual(c.db.execute('SELECT count(*) FROM orders').fetchone(),(0,));c.close()
if __name__=='__main__':unittest.main()
