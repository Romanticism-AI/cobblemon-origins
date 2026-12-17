"""Neutral voxel replay, exact scope and immutable existing reservations."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

import threshold_archive as a


class ArchiveAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packed=cls.path.read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.layout=json.loads(a.geography.PLAN.read_text())
        cls.mask,cls.job,cls.proof=a.contract(cls.raw,cls.layout)

    def test_reciprocal_realm_facing_approaches_are_neutral_only(self):
        for n,lim in zip(self.proof['approaches'],(280,470)):
            self.assertLess(n['steps'],lim)
            self.assertGreater(n['steps'],225)
            self.assertEqual(n['status'],'neutral_apron_only')
            self.assertGreater(abs(n['feet'][0]-n['reference_realm_anchor_missing_join'][0]),700)
        self.assertEqual(self.proof['zapdos'],'planned_no_authored_link')
        self.assertEqual(self.proof['status'],'neutral_built_offline_not_installed_no_cross_realm_links')

    def test_original_mask_byte_identical_and_neutral_nonoverlap(self):
        self.assertEqual(self.path.read_bytes(),self.packed)
        self.assertEqual(self.job['pinned_realm_mask_sha256'],sha256(self.raw).hexdigest())
        rows,overlap=a.geography.ownership(self.layout)
        self.assertEqual(overlap,0)
        cells=a.validate_export(self.raw,self.mask,self.job,rows)
        self.assertEqual(len(cells),self.proof['written_voxels'])
        self.assertTrue(all(a.geography.realm_at(rows,x,z)=='central' for x,y,z in cells))
        self.assertTrue(all('realm' not in c for c in self.job['chunks']))
        self.assertGreater(len(cells),75_000)

    def test_landmark_roof_and_bidirectional_internal_access(self):
        rows,_=a.geography.ownership(self.layout)
        cells=a.validate_export(self.raw,self.mask,self.job,rows)
        x,y,z=a.ARCHIVE
        self.assertEqual(cells[x,y-1,z],'stone_bricks')
        self.assertNotIn((x,y+1,z),cells)
        self.assertEqual(cells[x,83,z],'smooth_basalt')
        self.assertIn('copper_block',set(cells.values()))
        both=[a.vox_dist(cells,entry) for entry in (a.WEST_END,a.SOUTH_END)]
        self.assertTrue(all(a.ARCHIVE in d for d in both))
        self.assertIn(a.SOUTH_END,both[0])
        self.assertEqual(both[0][a.SOUTH_END],both[1][a.WEST_END])

    def test_tampered_job_digest_or_live_flag_is_rejected(self):
        rows,_=a.geography.ownership(self.layout)
        with self.assertRaises(ValueError):
            a.validate_export(self.raw,self.mask,{**self.job,'private_test':False},rows)
        with self.assertRaises(ValueError):
            a.validate_export(self.raw,self.mask,{**self.job,'neutral_mask_sha256':'0'*64},rows)


if __name__=='__main__':
    ArchiveAcceptance.path=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
