"""Fail-closed archive replay and dry line-of-sight regression."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from rushwater_sedge_backswale import REG,build,ray
from verify_rushwater_sedge_backswale import EXACT

FIXTURE=None


class SedgeBank(unittest.TestCase):
    def test_fern_is_visually_passable_but_stone_blocks(self):
        p,q=(0,80,0),(4,80,0)
        self.assertTrue(ray({},p,q))
        self.assertTrue(ray({(2,81,0):'fern'},p,q))
        self.assertFalse(ray({(2,81,0):'tuff'},p,q))

    def test_wrong_input_cannot_write_output(self):
        with TemporaryDirectory() as td:
            d=Path(td);bad=d/'bad';bad.write_bytes(b'not the approved terrain/catalogue')
            with self.assertRaisesRegex(ValueError,'exact early terrain'):
                build(bad,bad,bad,d/'out.zip')
            self.assertFalse((d/'out.zip').exists())

    def test_exact_replay_never_emits_runtime_or_new_population(self):
        if FIXTURE is None:self.skipTest('Provide exact latest geometry, mask and canonical catalogue')
        with TemporaryDirectory() as td:
            d=Path(td);a=d/'review.zip'
            result=build(FIXTURE.parent,FIXTURE.mask,FIXTURE.catalog,a)
            self.assertEqual(result['archive'],EXACT)
            self.assertEqual((result['family'],result['proposedLevel'],result['bedClayFootprint'],result['bodyAirCells']),('F005',3,9,27))
            self.assertEqual(result['dryWithdrawalBothWays'],14)
            with ZipFile(a) as q,ZipFile(FIXTURE.parent) as p:
                self.assertEqual([n for n in q.namelist() if n.startswith('region/') and p.read(n)!=q.read(n)],[REG])
                self.assertFalse(any('datapack' in n or 'entities' in n for n in q.namelist()))
            self.assertFalse(result['spawnEnabled'] or result['occupiedBed'] or result['fluidsPlaced'] or result['resourceNodesPlaced'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask','catalog'):p.add_argument('--'+n,type=Path)
    FIXTURE,rest=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('all three exact replay inputs are required')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*rest])
