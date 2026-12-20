"""Unit guards and exact archive replay for the OFF moraine sill."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from iceglass_moraine_sill import REG, ROWS, author, build

EXPECTED='b52e5629fd9c324d354edeaa5705c6afa5979099db0d0710f9ab2bc0989d1359'
FIXTURE=None


class MoraineSill(unittest.TestCase):
    def fixture(self):
        original={(x,a):h for x,a,h,_,_,_ in ROWS}
        inherited=original|{(x,b):y for x,_,_,b,y,_ in ROWS}
        return inherited,lambda x,z:(x,z) in original

    def test_dry_grade_and_reject_occupied_column(self):
        inherited,auth=self.fixture()
        blocks,cols,feet=author(inherited,auth)
        self.assertEqual((len(blocks),len(cols),len(feet)),(980,70,5))
        self.assertEqual({abs(a[2]-b[2]) for a,b in feet},{15})
        with self.assertRaisesRegex(ValueError,'old occupied column'):
            author(inherited|{(-1609,-1867):80},auth)
        with self.assertRaisesRegex(ValueError,'authority differs'):
            author(inherited,lambda x,z:True)

    def test_wrong_source_is_rejected_before_output(self):
        with TemporaryDirectory() as w:
            p=Path(w);bad=p/'bad.zip';bad.write_bytes(b'not the exact union')
            with self.assertRaisesRegex(ValueError,'exact matched'):
                build(bad,bad,bad,p/'result.zip')
            self.assertFalse((p/'result.zip').exists())

    def test_replay_native_archive(self):
        if FIXTURE is None:self.skipTest('Needs exact matched, codec and late-front archive fixtures')
        f=FIXTURE
        with TemporaryDirectory() as w:
            p=Path(w)/'result.zip';r=build(f.source,f.codec,f.late,p)
            self.assertEqual(r['archive'],EXPECTED)
            self.assertEqual((r['newColumns'],r['newVoxels'],r['touchedChunks']),(70,980,2))
            with ZipFile(p) as a, ZipFile(f.codec) as b:
                self.assertEqual([n for n in a.namelist() if n.startswith('region/') and a.read(n)!=b.read(n)],[REG])
            self.assertFalse(r['deploymentAuthorized'] or r['runtimeVerified'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('source','codec','late'):p.add_argument('--'+k,type=Path)
    FIXTURE,rest=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('supply all three exact build inputs')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*rest])
