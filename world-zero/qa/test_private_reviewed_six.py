"""Offline regression controls for the six-region package."""
from pathlib import Path
import os
import tempfile
import unittest
from zipfile import ZipFile

from build_private_reviewed_six import HOSTED, ASH, WORLD, exact, region_diff


class ReviewedSixTest(unittest.TestCase):
    def test_unknown_bytes_fail_pin(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'not-hosted.zip'
            p.write_bytes(b'wrong package')
            with self.assertRaisesRegex(ValueError,'unreviewed SHA-256'):
                exact(p,HOSTED)

    @unittest.skipUnless(os.getenv('ORIGINS_SIX_FIXTURES'),'exact candidate fixtures not supplied')
    def test_exact_ashford_diff_and_reversed_diff_rejected(self):
        root=Path(os.environ['ORIGINS_SIX_FIXTURES'])
        with ZipFile(root/'stage20-865e.zip') as hosted, \
             ZipFile(root/'ember-shale-bench-verified/Ashford-Shale-Bench-Geometry.zip') as ashford:
            old=hosted.read(WORLD+'/'+ASH)
            new=ashford.read(ASH)
        dirty,add,cols,_,mats=region_diff(ASH,old,new,1,4,0)
        self.assertEqual(dirty,{(-63,39)})
        self.assertEqual(len(add),4)
        self.assertEqual(cols,0)
        self.assertEqual(sum(mats.values()),4)
        with self.assertRaisesRegex(ValueError,'replaced or removed block'):
            region_diff(ASH,new,old,1,4,0)


if __name__=='__main__':
    unittest.main()
