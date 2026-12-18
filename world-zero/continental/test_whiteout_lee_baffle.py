"""Focused exact rebuild and scope test for the private Whiteout terrain."""
import argparse
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from whiteout_lee_baffle import BLOCKS, REGION, WORLD, build, exact, L10, read_region


class WhiteoutLeeBaffle(unittest.TestCase):
    def test_exact_rebuild_and_differential(self):
        with tempfile.TemporaryDirectory(prefix='whiteout-lee-baffle-repro-') as root:
            out=Path(root)/'rebuild'
            report=build(args.hosted,args.approach,args.dungeon,out)
            for target in ('Whiteout-Lee-Baffle-Private.zip','Whiteout-Lee-Baffle-Anvil-Audit-Input.zip',
                           'Whiteout-Lee-Baffle-Proof.json'):
                self.assertEqual((out/target).read_bytes(),(args.candidate/target).read_bytes())
            with ZipFile(out/'Whiteout-Lee-Baffle-Private.zip') as z:
                _, new=read_region(z.read(REGION))
            with ZipFile(args.hosted) as z:
                _, old=read_region(z.read(WORLD+'/'+REGION))
        self.assertEqual(new,old|BLOCKS)
        self.assertEqual(set(new)-set(old),set(BLOCKS))
        self.assertEqual((report['writtenChunks'],report['existingPacketsUnchanged']),(1,98))
        self.assertEqual(report['preservedApproachSteps'],42)
        self.assertEqual(report['unchangedExactTravelFeet'],442)
        self.assertEqual(len(report['standingEyeRays']),3)
        self.assertFalse(report['serverStarted'])
        self.assertFalse(report['defaultSaveChanged'])

    def test_does_not_trust_an_altered_dungeon_proof(self):
        with tempfile.TemporaryDirectory(prefix='whiteout-lee-baffle-negative-') as root:
            p=Path(root)/'changed.json'
            p.write_bytes(args.dungeon.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'unexpected exact source'):
                exact(p,L10)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('hosted','approach','dungeon','candidate'):
        p.add_argument(field,type=Path)
    args=p.parse_args()
    unittest.main(argv=[__file__])
