from pathlib import Path
from zipfile import ZipFile
from unittest import TestCase,main
import os
from cinderwake_scar import BOX,PARENT,compose,load,sections,sha

class Cinderwake(TestCase):
    def test_irregular_profile_not_repeating_paint_strip(self):
        rows=list(sections());self.assertEqual(len(rows),197)
        self.assertEqual(len({x for x,*_ in rows}),len(rows))
        self.assertGreater(len({round(mid) for _,mid,*_ in rows}),30)
        self.assertGreater(len({round(depth) for *_,depth in rows}),6)
    def test_exact_new_substrate_geometry(self):
        p=os.environ.get('CINDERWAKE_PARENT')
        if not p:self.skipTest('Supply pinned authored habitat fronts')
        self.assertEqual(sha(Path(p).read_bytes()),PARENT)
        with ZipFile(p) as z:
            _,g=load((z,),BOX);before=g[z]
        after,r=compose(before)
        self.assertEqual((r['trailSteps'],r['anchoredScrubTreeForms']),(259,6))
        self.assertEqual((r['maximumErosion'],r['maximumNewRim']),(9,15))
        self.assertEqual((len(after.keys()-before.keys()),len(before.keys()-after.keys())),(10671,12987))
        self.assertFalse(r['activeLava'])
if __name__=='__main__':main()
