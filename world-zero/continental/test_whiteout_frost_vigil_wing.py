"""Geometric negative tests against the exact historical Whiteout archive."""
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from whiteout_frost_vigil_wing import FEATURES,HOST,NATIVE,RC,REGION,check,design,pinned,read,signed_job


@unittest.skipUnless(os.getenv('WHITEOUT_WING_NATIVE_TEST'), 'Requires exact offline review inputs')
class NativeWhiteoutWing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=Path(os.environ['WHITEOUT_WING_NATIVE_TEST'])
        archive=b/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip'
        pinned(archive.read_bytes(),HOST)
        with ZipFile(archive) as z:_,cls.old=read(pinned(z.read(REGION),NATIVE),RC)
        t=b/'terrain'/'dungeons'/'whiteout'
        cls.r=json.loads((t/'Whiteout-Roost-L10-Proof.json').read_text())
        j=signed_job([t/'whiteout_l10a.json',t/'whiteout_l10b.json'],b/'terrain'/'continent'/'Continental-Masks.json.gz')
        cls.cols={p[::2] for p in j}
        cls.art=design(cls.old)

    def test_exact_movement_pair_and_escape(self):
        p=check(self.old,self.art,self.r,self.cols)
        self.assertEqual(11017,p['oldStances'])
        self.assertEqual([139,164,30,44],p['signedSamples'])
        self.assertFalse(p['oldStaticRiseWarnings'])
        self.assertEqual(self.r['retreat_when_primary_sealed'],
                         {name:q[0] for name,q in p['sealedRetreatToOldTrailAndMouth'].items()})

    def test_occupied_block_replacement_is_refused(self):
        with self.assertRaisesRegex(ValueError,'original wall'):
            check(self.old,self.art|{FEATURES['wall'][1]:'diorite'},self.r,self.cols)

    def test_escape_footprint_cannot_be_edited(self):
        with self.assertRaisesRegex(ValueError,'historical wall'):
            check(self.old,self.art|{(-605,162,-2246):'diorite'},self.r,self.cols)

    def test_old_reader_target_change_is_refused_even_if_geometry_is_unchanged(self):
        old=dict(self.old)
        old[FEATURES['vault'][1]]='calcite'
        with self.assertRaisesRegex(ValueError,'bearing first-hit'):
            check(old,self.art,self.r,self.cols)

    def test_lost_anchor_alters_historical_architecture(self):
        old=dict(self.old)
        del old[-594,168,-2259]
        with self.assertRaisesRegex(ValueError,'flank wall'):
            design(old)

if __name__=='__main__':
    unittest.main()
