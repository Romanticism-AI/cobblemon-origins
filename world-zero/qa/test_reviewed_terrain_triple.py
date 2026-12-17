"""Static mutation checks using exact completed private pair and triple exports."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from build_reviewed_terrain_triple import (
    compare, overlay, reviewed_galespine, zip_item,
)


class ReviewedTriple(unittest.TestCase):
    def test_exact_reviewed_artifacts(self):
        self.assertEqual(compare(args.pair_rehearsal,args.triple_geometry,args.triple_meta,
                                 args.triple_rehearsal),18)

    def test_mutated_galespine_native_receipt_rejected(self):
        with TemporaryDirectory() as temp:
            forged=Path(temp)/'receipt.json'
            forged.write_bytes(args.galespine_native.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'independently reviewed'):
                reviewed_galespine(args.galespine_geometry,forged)

    def test_same_region_cannot_certify_wrong_coordinate(self):
        raw,evidence=reviewed_galespine(args.galespine_geometry,args.galespine_native)
        evidence['added_blocks'][0][1]+=1
        with TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError,'coordinate/material delta'):
                overlay(args.pair_geometry,Path(temp)/'result.zip',raw,evidence)

    def test_runtime_pack_change_rejected(self):
        with TemporaryDirectory() as temp:
            forged=Path(temp)/'fake.zip'
            with ZipFile(args.triple_rehearsal) as src, ZipFile(forged,'x') as dst:
                pack=next(n for n in src.namelist() if '/datapacks/' in n)
                for name in src.namelist():
                    zip_item(dst,name,src.read(name)+(b' ' if name==pack else b''))
            with self.assertRaisesRegex(ValueError,'unexpected rehearsal bytes changed'):
                compare(args.pair_rehearsal,args.triple_geometry,args.triple_meta,forged)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('pair-geometry','pair-rehearsal','triple-geometry','triple-meta','triple-rehearsal',
                'galespine-geometry','galespine-native'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    unittest.main(argv=[__file__])
