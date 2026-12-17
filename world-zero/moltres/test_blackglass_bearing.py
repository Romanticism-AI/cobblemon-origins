import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT),str(ROOT/'continental')]
from moraine_approach import unpack
from moltres.blackglass_bearing import compose, sculpture, SHAFT, CUE_POINTS, verify_geometry
from sparse_world import DRY


class BlackglassBearing(unittest.TestCase):
    def test_mass_hung_above_room_preserves_asymmetric_slit(self):
        blocks = sculpture()
        self.assertEqual(len(blocks),34)
        self.assertEqual({p[1] for p in blocks},{105})
        self.assertEqual(len({p[0] for p in blocks}),12)
        self.assertTrue(set(blocks.values()) <= DRY)
        self.assertFalse(any((x,105,z) in blocks for x,z in SHAFT))
        self.assertNotIn((-1208,105,2053),blocks)
        for _,point,material in CUE_POINTS:
            self.assertEqual(blocks[point],material)

    @unittest.skipUnless(all(os.environ.get(k) for k in ('HOIST_JOB','HOIST_PROOF','HOIST_MASK')),
                         'set the exact canonical dungeon job, proof and continental mask')
    def test_exact_canonical_geometry_and_fail_closed(self):
        job,proof,mask=(Path(os.environ[k]) for k in ('HOIST_JOB','HOIST_PROOF','HOIST_MASK'))
        old=unpack(json.loads(job.read_text()))
        witness=json.loads(proof.read_text())
        emitted, report, merged=compose(mask,job,proof,old)
        self.assertEqual(emitted['job_id'],'hoist_bearing')
        self.assertEqual(report['blocks'],34)
        self.assertEqual(len(report['first_eye_rays']),2)
        self.assertTrue(report['exact_canonical_jump_envelope_unchanged'])
        self.assertFalse(report['writes_existing_blocks'])
        self.assertEqual(set(unpack(emitted)) & set(old),set())
        self.assertEqual(merged['job_id'],'blackglass_l6')
        self.assertEqual(unpack(merged),old|unpack(emitted))
        self.assertTrue(report['preserves_original_column_owner'])
        q=next(iter(sculpture()))
        with self.assertRaisesRegex(ValueError,'existing block'):
            verify_geometry(old|{q:'andesite'},witness)
        x,y,z=q
        with self.assertRaisesRegex(ValueError,'bonded'):
            verify_geometry({k:v for k,v in old.items() if k!=(x,y+1,z)},witness)
        with self.assertRaisesRegex(ValueError,'exact canonical'):
            compose(mask,job,job,old)


if __name__=='__main__':
    unittest.main()
