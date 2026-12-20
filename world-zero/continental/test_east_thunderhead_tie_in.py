from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
from east_thunderhead_tie_in import ROWS,author,build

class GradedScree(unittest.TestCase):
    def fixture(self):
        return {(x,y,z):'tuff' for z,l,h0,r,h1 in ROWS for x,y in ((l,h0),(r,h1))}
    def test_profile_is_natural_width_and_old_unchanged(self):
        old=self.fixture();blocks,ground=author(old)
        self.assertFalse(old.keys()&blocks.keys())
        self.assertEqual((len(ground),len(blocks)),(33,462))
        self.assertEqual(len({z for x,z in ground}),5)
    def test_obstructed_or_changed_seam_refusal(self):
        old=self.fixture();old[2192,125,-595]='andesite'
        with self.assertRaises(ValueError):author(old)
        old=self.fixture();old.pop((2189,129,-595))
        with self.assertRaises(ValueError):author(old)
    @unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_ZAPDOS_SUBSTRATE','ORIGINS_ZAPDOS_CODEC','ORIGINS_RESERVE_MASK')),'exact substrate inputs')
    def test_exact_native_tie_archive(self):
        with TemporaryDirectory() as d:
            r=build(Path(os.environ['ORIGINS_ZAPDOS_SUBSTRATE']),Path(os.environ['ORIGINS_ZAPDOS_CODEC']),Path(os.environ['ORIGINS_RESERVE_MASK']),Path(d)/'tie.zip')
            self.assertEqual(r['archive'],'4b3567f805895c6fb61365aea206717e3811e4e5f69842e1458f9a42f8fd1bf4')
            self.assertEqual(r['oldOccupiedVoxelsChanged'],0)
            self.assertEqual(r['newColumns'],33)

if __name__=='__main__':unittest.main()
