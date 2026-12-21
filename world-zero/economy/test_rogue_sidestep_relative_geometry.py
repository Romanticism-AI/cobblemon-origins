import os,unittest
from pathlib import Path
import audit_rogue_sidestep_relative_geometry as m

class Envelope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('REVIEW','BASELINE','V1','V2')
        if not all(os.getenv('ORIGINS_ROGUE_ENVELOPE_'+n) for n in names):raise unittest.SkipTest('exact authored artifacts required')
        cls.paths=tuple(Path(os.environ['ORIGINS_ROGUE_ENVELOPE_'+n]) for n in names)

    def test_continuous_bound_and_all_exact_cells(self):
        points=m.command_envelope(self.paths[0].read_bytes());self.assertEqual(len(points),27)
        self.assertEqual(set(points),{(x,y,z) for x in range(-1177,-1174) for y in range(115,118) for z in range(-503,-500)})
        for target in self.paths[2:]:
            d=m.audit(*self.paths[:2],target)
            self.assertTrue(d['allExact']);self.assertEqual(d['solidSupportCells'],9);self.assertEqual(d['airCells'],18)
            self.assertFalse(d['nativeMovementVerified']);self.assertFalse(d['nativeActorAndChunkLoadVerified'])

    def test_changed_review_is_refused(self):
        with self.assertRaises(ValueError):m.command_envelope(self.paths[0].read_bytes()+b'\x00')

if __name__=='__main__':unittest.main()
