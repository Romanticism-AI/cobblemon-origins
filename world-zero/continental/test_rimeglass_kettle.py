from pathlib import Path
from unittest import TestCase,main
from zipfile import ZipFile
import os
from rimeglass_kettle import BOX,PARENT,bands,load,sculpt,sha

class Rimeglass(TestCase):
    def test_sections_are_hand_curved_and_unequal(self):
        r=list(bands())
        self.assertEqual(len(r),212)
        self.assertGreater(len({round(m) for _,m,*_ in r}),20)
        self.assertGreater(len({round(q) for *_,q in r}),7)
    def test_actual_native_geom(self):
        parent=os.environ.get('RIMEGLASS_HABITAT_FRONTS')
        if not parent:self.skipTest('Exact Fronts archive required')
        self.assertEqual(sha(Path(parent).read_bytes()),PARENT)
        with ZipFile(parent) as z:
            _,base=load((z,),BOX);before=base[z]
        after,p=sculpt(before)
        self.assertEqual((p['scourColumns'],p['moraineColumns'],p['trailSteps']),(4515,5107,260))
        self.assertEqual((p['maxScourDepth'],p['maxRimHeight']),(11,19))
        self.assertFalse(p['liquidWater'])
        self.assertEqual((len(after.keys()-before.keys()),len(before.keys()-after.keys())),(40624,20927))

if __name__=='__main__':main()
