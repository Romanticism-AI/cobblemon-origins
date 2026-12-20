"""Cross-section controls for the Whiteout lee geometry."""
import unittest

from whiteout_lee_escarpment import BANDS,intervals,plan,site

class EscarpmentChecks(unittest.TestCase):
    def shape(self):
        old={};new={}
        for z in range(BANDS[0][0],BANDS[-1][0]+1):
            cx=round(intervals(z)[0])
            for x in range(cx-22,cx-9):old[x,z]=143
            for x in range(cx+13,cx+34):new[x,z]=139
        return old,new

    def test_native_banks_determine_cut_not_anchors(self):
        old,new=self.shape();z=-2344
        W,E,yw,ye,depth,frozen=site(z,old,new)
        self.assertEqual((yw,ye),(143,139))
        self.assertGreater(E-W,15)
        self.assertGreater(depth,6)
        self.assertGreater(frozen,.5)

    def test_contiguous_dry_mass_and_no_raised_historic_shortcut(self):
        old,new=self.shape();occ=old.keys()|new.keys()
        voxels,tops,_,caps=plan(old,new,occ)
        self.assertFalse(tops.keys()&occ)
        self.assertGreater(caps.get('blue_ice',0),0)
        for (x,z),(a,b) in tops.items():
            self.assertGreaterEqual(b-a,16)
            self.assertTrue(all((x,y,z) in voxels for y in range(a,b+1)))
            if (x-1,z) in old:self.assertLessEqual(b,old[x-1,z]-4)

if __name__=='__main__':unittest.main()
