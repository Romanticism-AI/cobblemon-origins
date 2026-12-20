"""The held bank is additive and inert, and its sightline is exact."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from iceglass_frostiron_workface import REG,HOST,build,first_hit
from verify_iceglass_frostiron_workface import EXACT

FIXTURE=None


class Workface(unittest.TestCase):
    def test_ray_stops_at_first_native_solid(self):
        p,target=(0,80,0),(4,81,0)
        fake={target:'terracotta'}
        self.assertEqual(first_hit(fake,p,target),target)
        self.assertEqual(first_hit(fake|{(2,81,0):'andesite'},p,target),(2,81,0))
        self.assertIsNone(first_hit(fake,p,(-4,81,0)))

    def test_wrong_parent_precedes_any_output(self):
        with TemporaryDirectory() as wd:
            d=Path(wd);bad=d/'incorrect.zip';bad.write_bytes(b'other terrain')
            with self.assertRaisesRegex(ValueError,'exact two-sill'):
                build(bad,d/'does-not-exist.gz',d/'out.zip')
            self.assertFalse((d/'out.zip').exists())

    def test_exact_inert_bank_byte_replay(self):
        if FIXTURE is None:self.skipTest('The exact paired terrain and continental mask are required')
        with TemporaryDirectory() as wd:
            out=Path(wd)/'review.zip'; proof=build(FIXTURE.paired,FIXTURE.mask,out)
            self.assertEqual(proof['archive'],EXACT)
            self.assertEqual(proof['visibleInertFace'],HOST)
            self.assertEqual(proof['faceBlock'],'minecraft:terracotta')
            self.assertTrue(proof['firstHitBothEyes'] and proof['oppositeAimRejected'])
            self.assertEqual((proof['priorOccupiedColumnsChanged'],proof['untouchedSignedTiePackets']),(0,6))
            with ZipFile(FIXTURE.paired) as p,ZipFile(out) as q:
                self.assertEqual([n for n in p.namelist() if n.startswith('region/') and p.read(n)!=q.read(n)],[REG])
                self.assertFalse(any('datapack' in n for n in q.namelist()))
            self.assertFalse(proof['nodesInstalled'] or proof['runtimeActivated'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('paired','mask'):p.add_argument('--'+n,type=Path)
    FIXTURE,rest=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('both exact replay inputs required')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*rest])
