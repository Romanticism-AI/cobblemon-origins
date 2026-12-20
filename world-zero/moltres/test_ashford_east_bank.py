from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ashford_east_bank import BASE, REVIEW, ID, make, read
from freight_and_outwash import mask_lookup
from sparse_world import bounded_read, strict


class AshfordEastBank(unittest.TestCase):
    def test_unknown_or_missing_baseline_refused(self):
        with TemporaryDirectory() as tmp:
            foreign=Path(tmp)/'geometry.zip'
            with self.assertRaisesRegex(ValueError,'regular'):
                read(foreign)
            foreign.write_bytes(b'unrecognized geometry')
            with self.assertRaisesRegex(ValueError,'Unreviewed'):
                read(foreign)

    def test_absent_road_cannot_manufacture_a_bank(self):
        with self.assertRaisesRegex(ValueError,'rim reference'):
            make({}, {})

    @unittest.skipUnless(environ.get('ORIGINS_GEOMETRY') and environ.get('ORIGINS_MASK'),
                         'exact canonical or review geometry plus mask not supplied')
    def test_broad_current_real_geometry(self):
        old,checksum=read(Path(environ['ORIGINS_GEOMETRY']))
        self.assertIn(checksum,(BASE,REVIEW))
        grid=mask_lookup(strict(bounded_read(Path(environ['ORIGINS_MASK']))),'moltres')
        candidate,proof=make(old,grid)
        self.assertFalse({p[::2] for p in candidate}&{p[::2] for p in old})
        self.assertEqual((len(candidate),proof['newColumns'],proof['newReachableColumns']),
                         (74776,5752,5167))
        self.assertEqual((proof['signedDryStances'],proof['preservedOldRoadDistances']),(253,2277))
        self.assertEqual((proof['cleanNewEyeRays'],proof['totalEyeRays']),(19,20))
        self.assertFalse(proof['compatibleWithV1'])
        self.assertFalse(proof['activated'])
        self.assertNotEqual(ID,'ashford_east')


if __name__=='__main__':
    unittest.main()
