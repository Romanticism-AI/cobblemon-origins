import tempfile, unittest, json
from pathlib import Path
from corrected_owner_cache_publisher import CorrectedOwnerCachePublisher
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_owner_fence import *
from test_corrected_owner_fence import U,H

class Test(unittest.TestCase):
 def test_first_phase_no_native_authority_and_sequence_handoff(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);path=root/'control.frame';boot=U(99);runtime=H(100)
   keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))}
   mux=CorrectedOwnerRuntimeMux(boot,explicit=True)
   j=CorrectedOwnerFenceJournal(root/'owner.db',U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,mux);mux.attach(j)
   p=CorrectedOwnerCachePublisher(j,mux,boot,runtime,path,b'Y'*32,explicit=True)
   self.assertGreater(p.step(),0)
   first=json.loads(path.read_bytes()[32:]);self.assertEqual(first['sequence'],1);self.assertEqual(first['active'],[]);self.assertEqual(first['deathHeld'],[])
   self.assertFalse(mux.sealed)
   plan=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(1),U(2),U(3),U(4),U(5),'ORIGIN',1,2**33,2**33+40,H(1))
   tag=digest(keys[plan.lane],DOMAIN+b'PLAN\0'+canonical(plan.body()),'sha256')
   with self.assertRaises(Refused):j.reserve(plan,tag,plan.observed+1)
   self.assertEqual(j.db.execute('SELECT count(*) FROM owner_operation').fetchone()[0],0)
   self.assertIsNone(p.step())
   successor=CorrectedOwnerCachePublisher(j,mux,boot,runtime,path,b'Y'*32,explicit=True)
   self.assertGreater(successor.step(),0);self.assertEqual(json.loads(path.read_bytes()[32:])['sequence'],2)
   with self.assertRaises(Refused):CorrectedOwnerCachePublisher(j,mux,U(98),runtime,path,b'Y'*32,explicit=True)
   path.write_bytes(b'x'+path.read_bytes()[1:])
   another=CorrectedOwnerCachePublisher(j,mux,boot,runtime,path,b'Y'*32,explicit=True)
   with self.assertRaises(Refused):another.step()
   j.close()
if __name__=='__main__':unittest.main()
