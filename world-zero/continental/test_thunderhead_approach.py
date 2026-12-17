"""Geometry, exact mask ownership, and full Zapdos-chain checks."""
import gzip
from pathlib import Path
import sys
import unittest
import thunderhead_approach as a


class ThunderheadLegAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(cls.mask_path.read_bytes())
        cls.r,cls.jobs=a.report()

    def test_physical_route_both_directions_and_earlier_connection(self):
        r=self.r
        self.assertEqual((r['start'],r['end']),((2352,104,224),(1971,143,-918)))
        self.assertEqual((r['old_edge'],r['new_edge']),((2352,113,213),(2352,113,212)))
        self.assertEqual(r['measured_steps'],r['reverse_steps'])
        self.assertEqual(r['measured_steps'],r['preview_water_steps'])
        self.assertGreater(r['full_realm_geometry_steps_from_stormlee'],6000)
        self.assertLess(r['full_realm_geometry_steps_from_stormlee'],6350)
        for (x,y,z),(X,Y,Z) in zip(r['route'],r['route'][1:]):
            self.assertEqual(abs(x-X)+abs(z-Z),1)
            self.assertLessEqual(abs(y-Y),1)

    def test_earlier_columns_intact_and_new_branch(self):
        prev,water,new,path,branch=a.build_terrain()
        b,w,m,*_=a.previous.terrain()
        self.assertEqual(prev,{**b,**m})
        self.assertEqual(water,w)
        self.assertTrue({(x,z) for x,y,z in new}.isdisjoint({(x,z) for x,y,z in (set(prev)|set(water))}))
        self.assertTrue({'basalt','tuff','andesite','smooth_basalt','polished_tuff'}<=set(new.values()))
        self.assertTrue(all(v!='water' for v in new.values()))
        self.assertGreater(len(set(branch[0])-set(path)),25)
        self.assertGreater(len(set(branch[1])-set(path)),30)

    def test_all_guarded_jobs_on_exact_nonoverlapping_mask(self):
        self.assertEqual(len(self.jobs),13)
        seen=set()
        for name,vox in self.jobs.items():
            j=a.sparse.job_for('zapdos',name,vox,self.mask)
            s={(v['cx'],v['cz']) for v in j['chunks']}
            self.assertIs(j['private_test'],True)
            self.assertTrue(s.isdisjoint(seen))
            self.assertLess(len(s),37)
            self.assertLess(len(vox),42_000)
            self.assertTrue(all(x['realm']=='zapdos' for x in j['chunks']))
            seen|=s


if __name__=='__main__':
    ThunderheadLegAcceptance.mask_path=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
