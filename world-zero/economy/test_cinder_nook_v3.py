import os,unittest
from pathlib import Path
import author_cinder_nook_v3 as m
import audit_current_regional_cook_geometry as fixed
import audit_regional_cook_footprint_guard_delta as guard
from verify_regional_cook_footprint_routes import V3_NOOK

class V3Direct(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('V3','V1','V1_NOOK','REVIEW','V1_GLOBAL','RESULT')
        if not all(os.getenv('ORIGINS_V3_NOOK_'+n) for n in names):raise unittest.SkipTest('exact V3 and V1 evidence inputs required')
        cls.paths=tuple(Path(os.environ['ORIGINS_V3_NOOK_'+n]) for n in names)
        cls.raw,cls.proof=m.build(*(p.read_bytes() for p in cls.paths[:5]))

    def test_direct_native_output_and_cave_unmodified(self):
        self.assertEqual(m.f.expansion.h(self.raw),V3_NOOK);self.assertEqual(self.raw,self.paths[5].read_bytes())
        self.assertEqual(self.proof['nativeCellsAdded'],14);self.assertEqual(self.proof['oldOccupiedCellsChanged'],0);self.assertEqual(self.proof['unchangedV3Regions'],52)
        self.assertEqual(len(self.proof['touchedChunks']),7);self.assertTrue(self.proof['sourceCookRegionsDisjointFromV3Cave']);self.assertFalse(self.proof['visualApproval'])
        _,old=m.unpack(self.paths[0].read_bytes());_,new=m.unpack(self.raw);self.assertEqual(old[m.CAVE],new[m.CAVE])

    def test_all29_actual_fixed_guards_only_intended_delta(self):
        proof=guard.audit(self.paths[3],self.paths[0],self.paths[5]);self.assertEqual(proof['status'],{'exact':1440,'intentional':42});self.assertEqual(proof['changedOccurrences'],56)
        self.assertEqual(proof['unrelatedConditionsAltered'],0);self.assertFalse(proof['runtimeActivated'])

    def test_wrong_lineage_rejected(self):
        args=[p.read_bytes() for p in self.paths[:5]];args[4]+=b'\x00'
        with self.assertRaises(ValueError):m.build(*args)

if __name__=='__main__':unittest.main()
