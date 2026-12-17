"""Regression for the actual dry forward/reverse corridor and selected jobs."""
import gzip
from pathlib import Path
import sys
import unittest

import fulgar_approach as a


class FulgarAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(cls.mask_path.read_bytes())
        cls.proof,cls.jobs=a.prove()

    def test_exact_physical_bidirectional_leg(self):
        p=self.proof
        self.assertEqual((p['start'],p['end']),((1568,65,672),(2352,104,224)))
        self.assertEqual(p['connection'],[(1568,71,687),(1568,71,688)])
        self.assertEqual(p['physical_steps'],p['reverse_steps'])
        self.assertEqual(p['physical_steps'],p['preview_water_steps'])
        self.assertGreater(p['physical_steps'],1970)
        self.assertLess(p['physical_steps'],2100)
        for (x,y,z),(X,Y,Z) in zip(p['route'],p['route'][1:]):
            self.assertEqual(abs(x-X)+abs(z-Z),1)
            self.assertLessEqual(abs(y-Y),1)

    def test_earlier_dry_and_water_untouched(self):
        prev,water,new,main,branches=a.terrain()
        dry,wet,others,*_=a.r.build_terrain()
        self.assertEqual(prev,{**dry,**others})
        self.assertEqual(water,wet)
        self.assertTrue({(x,z) for x,y,z in new}.isdisjoint({(x,z) for x,y,z in (set(prev)|set(water))}))
        self.assertTrue(all(v!='water' for v in new.values()))
        self.assertTrue({'tuff','polished_tuff','andesite','basalt'}<=set(new.values()))
        self.assertGreater(len(set(branches[0])-set(main)),40)
        self.assertGreater(len(set(branches[1])-set(main)),25)

    def test_guarded_jobs_own_only_zapdos_and_do_not_share_chunks(self):
        owned=set()
        self.assertEqual(len(self.jobs),13)
        for k,vox in self.jobs.items():
            j=a.f.job_for('zapdos',k,vox,self.mask)
            coords={(n['cx'],n['cz']) for n in j['chunks']}
            self.assertEqual(j['job_id'],k)
            self.assertIs(j['private_test'],True)
            self.assertTrue(all(n['realm']=='zapdos' for n in j['chunks']))
            self.assertTrue(owned.isdisjoint(coords))
            owned.update(coords)
            self.assertLess(len(vox),36_000)
            self.assertLess(len(coords),35)


if __name__=='__main__':
    FulgarAcceptance.mask_path=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
