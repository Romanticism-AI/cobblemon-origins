from pathlib import Path
from unittest import TestCase
from zipfile import ZipFile
import os

from ranged_drills import ROOT, ALLOWED, build, merge

class RangedDrills(TestCase):
    def test_writes_only_the_two_private_paths(self):
        path=os.getenv('ORIGINS_EXACT_DRILLS')
        if not path:self.skipTest('need exact archived Drills pack')
        base=Path(path)
        with ZipFile(base) as z: original={k:z.read(k).decode() for k in z.namelist()}
        after=build(base)
        self.assertEqual({n for n in after if after[n]!=original.get(n)},
                         {ROOT+p+'.mcfunction' for lane in ALLOWED for p in lane})
        for path in ('load','tick','trace','impact','role/1','role/2','role/5'):
            n=ROOT+path+'.mcfunction'
            self.assertEqual(original[n],after[n])

    def test_no_unexpected_shared_state_replacements(self):
        def name(k):return ROOT+k+'.mcfunction'
        base={name('role/3'):'old hunter',name('role/4'):'old mage',name('load'):'original'}
        hunter=base|{name(k):'hunter' for k in ALLOWED[0]}
        mage=base|{name(k):'mage' for k in ALLOWED[1]}
        self.assertEqual(merge(base,(hunter,mage))[name('load')],'original')
        with self.assertRaisesRegex(ValueError,'overlap'):
            merge(base,(hunter,mage|{name('role/3'):'wrong'}))
        with self.assertRaisesRegex(ValueError,'removed'):
            merge(base,(hunter,{k:v for k,v in mage.items() if k!=name('load')}))
