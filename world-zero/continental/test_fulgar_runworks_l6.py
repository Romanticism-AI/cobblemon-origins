"""Exact dry Fulgar layout, physical choices, and approved mask regressions."""
import gzip
from math import floor
from pathlib import Path
import sys
import unittest

import fulgar_runworks_l6 as a
import moraine_approach as packed


class FulgarPhysicalAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.proof=a.verify(cls.raw)

    def test_catwalk_diversity_recovery_and_forced_return(self):
        p=self.proof
        self.assertEqual(p['level'],6)
        self.assertEqual(len(p['rooms']),3)
        self.assertEqual(len({p['catwalks'][name][2][1] for name in p['catwalks']}),3)
        self.assertTrue(p['both_alternatives_verified_with_closed_freight'])
        self.assertGreater(p['dry_return_steps_with_gate_blocked'],75)
        self.assertLess(p['dry_return_steps_with_gate_blocked'],98)
        self.assertEqual((p['dry_pit_recovery'][0][1],p['dry_pit_recovery'][-1][1]),(107,111))
        self.assertEqual(p['anchors']['guardian'],(2426,113,227))

    def test_protected_previous_footprint_and_exact_sparse_replay(self):
        old,water,blocks=a.build()
        self.assertTrue({(x,z) for x,y,z in blocks}.isdisjoint({(x,z) for x,y,z in {*old,*water}}))
        self.assertEqual(len(blocks),17210)
        self.assertEqual(blocks,packed.unpack(self.job))
        self.assertTrue(self.job['private_test'])
        self.assertEqual({chunk['realm'] for chunk in self.job['chunks']},{'zapdos'})
        self.assertEqual(self.proof['status'],'authored_dry_interior_no_runtime_no_install')
        self.assertTrue({'copper_block','smooth_basalt','stone_bricks','tuff_bricks'}<=set(blocks.values()))

    def test_readable_entry_and_actual_contact(self):
        old,_,new=a.build()
        self.assertEqual((a.ROAD_CONTACT,a.JOIN),((2363,113,227),(2364,113,227)))
        self.assertIn((2363,112,227),old);self.assertIn((2364,112,227),new)
        for x in range(2369,2376):
            self.assertNotIn((x,floor(114.62),227),new)
        for x,y,z in a.ANCHORS.values():
            self.assertIn((x,y-1,z),new)
            self.assertNotIn((x,y,z),new)
            self.assertNotIn((x,y+1,z),new)


if __name__=='__main__':
    MASK=sys.argv[1]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
