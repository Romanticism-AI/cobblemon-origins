import tempfile,unittest,json
from pathlib import Path
from corrected_owner_fence import *
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_integrated_worker_bootstrap import CorrectedIntegratedWorkerBootstrap,CORE_LANES
from test_corrected_owner_fence import U,H
class Test(unittest.TestCase):
 def test_incomplete_boot_never_seals_or_runs_action_worker(self):
  with tempfile.TemporaryDirectory() as t:
   path=Path(t);boot=U(99);mux=CorrectedOwnerRuntimeMux(boot,explicit=True);keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))}
   j=CorrectedOwnerFenceJournal(path/'owner.db',U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,mux);mux.attach(j)
   b=CorrectedIntegratedWorkerBootstrap(j,mux,boot,H(100),path/'cache',b'Y'*32,explicit=True)
   self.assertEqual(len(CORE_LANES),23)
   with self.assertRaises(Refused):b.step()
   none=dict.fromkeys('origin talent talent_folder ordinary capture guardian faction membership economy progression gear_read gear_commands gear_death drop'.split())
   with self.assertRaises(Refused):b.complete(**none)
   self.assertGreater(b.read_only_step(),0)
   self.assertEqual(json.loads((path/'cache').read_bytes()[32:])['active'],[])
   with self.assertRaises(Refused):b.complete(**none)
   self.assertFalse(mux.sealed);self.assertFalse(b.retired)
   self.assertEqual(j.db.execute('SELECT count(*) FROM owner_operation').fetchone()[0],0)
   mux.retire()
   with self.assertRaises(Refused):mux.seal(CORE_LANES)
   j.close()
if __name__=='__main__':unittest.main()
