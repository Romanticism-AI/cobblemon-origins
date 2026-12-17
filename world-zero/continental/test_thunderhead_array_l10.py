"""Actual open-air Thunderhead geometry, isolated dry return and protected jobs."""
import gzip
from hashlib import sha256
from pathlib import Path
import sys
import unittest

import thunderhead_array_l10 as a
import moraine_approach as packed


class ThunderheadPhysicalAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(Path(MASK).read_bytes())
        cls.job,cls.proof=a.verify(cls.raw)
        cls.prior,cls.water,cls.new=a.build()

    def test_open_sky_bowl_not_generic_enclosure(self):
        self.assertEqual(self.proof['level'],10)
        self.assertEqual(len(self.proof['rooms']),3)
        for k in ('test','lee_sill','guardian'):
            x,y,z=self.proof['anchors'][k]
            self.assertTrue(all((x,h,z) not in self.new for h in range(y,167)))
        x,y,z=self.proof['anchors']['prepare']
        self.assertIn((x,142,z),self.new)
        self.assertEqual(self.proof['verified_eye_rays'],['chart_entrance','array_mouth'])

    def test_physical_old_contact_and_return_with_sealed_gate(self):
        self.assertEqual((a.CONTACT,a.JOIN),((1963,137,-918),(1962,137,-918)))
        self.assertEqual(self.proof['road_to_entry_steps'],19)
        self.assertGreater(self.proof['return_when_array_gate_blocked_steps'],62)
        self.assertLess(self.proof['return_when_array_gate_blocked_steps'],75)
        self.assertTrue(self.proof['all_dry_even_with_previous_water_preview'])

    def test_exact_mask_replay_and_no_earlier_dungeon_changes(self):
        self.assertEqual(self.new,packed.unpack(self.job))
        self.assertEqual(len(self.new),16731)
        self.assertEqual(self.job['mask_sha256'],sha256(self.raw).hexdigest())
        self.assertTrue({(x,z) for x,y,z in self.new}.isdisjoint({(x,z) for x,y,z in {*self.prior,*self.water}}))
        self.assertTrue(self.job['private_test'])
        self.assertEqual(self.proof['status'],'authored_dry_interior_no_runtime_no_install')


if __name__=='__main__':
    MASK=sys.argv[1]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
