"""Three deterministic gates for the independent, default-off West Fan."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from iceglass_west_fan import LANES,REG,author,build
from compare_landscape_routes import feet_masks
from verify_iceglass_west_fan import EXACT,LazyFeet

FIXTURE=None


class WestFan(unittest.TestCase):
    def test_author_grade_layers_and_old_collision(self):
        old={(x,s):y for x,s,y,_,_,_ in LANES}
        prior=old|{(x,e):v for x,_,_,e,v,_ in LANES}
        flag=lambda x,z:(x,z) in old
        added,cols,ends=author(prior,flag)
        self.assertEqual((len(cols),len(added),len(ends)),(51,629,5))
        self.assertEqual([abs(a[2]-b[2]) for a,b in ends],[4,4,5,5,5])
        self.assertEqual({m for m in added.values()},{'andesite','calcite','tuff'})
        # The memory-bounded full sweep must still use the identical
        # low-level support/headroom masks as the original campaign audit.
        stairs={(i,0):i<<130 for i in range(64)}
        sparse=LazyFeet(stairs)
        self.assertEqual({k:sparse.get(k) for k in stairs},feet_masks(stairs))
        self.assertEqual(sparse.get((100,0),0),0)
        with self.assertRaisesRegex(ValueError,'overlaps existing occupied'):
            author(prior|{(-1617,-1905):65},flag)

    def test_reject_prior_mismatch_before_writing(self):
        with TemporaryDirectory() as w:
            d=Path(w);wrong=d/'wrong.zip';wrong.write_bytes(b'wrong first sill')
            with self.assertRaisesRegex(ValueError,'exact first sill'):
                build(wrong,wrong,d/'out.zip')
            self.assertFalse((d/'out.zip').exists())

    def test_byte_replay_preserves_first_native_sill(self):
        if FIXTURE is None:self.skipTest('Needs exact first sill and inherited late review')
        f=FIXTURE
        with TemporaryDirectory() as w:
            out=Path(w)/'comparison.zip'
            r=build(f.first,f.late,out)
            self.assertEqual(r['archive'],EXACT)
            self.assertEqual((r['touchedChunks'],r['firstSillPacketsPreserved']),(4,2))
            with ZipFile(out) as a,ZipFile(f.first) as b:
                self.assertEqual([k for k in a.namelist() if k.startswith('region/') and a.read(k)!=b.read(k)],[REG])
            self.assertFalse(r['deploymentAuthorized'] or r['runtimeVerified'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('first','late'):p.add_argument('--'+k,type=Path)
    FIXTURE,remaining=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('both replay archives required')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*remaining])
