"""Regression of both preserved river contacts and whole bounded dry corridor."""
from pathlib import Path
import gzip
import sys
import unittest

import reedglass_approach as z


class ReedglassAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(cls.mask.read_bytes())
        cls.proof,cls.band=z.prove()

    def test_exact_locations_full_walk_and_old_contacts(self):
        p=self.proof
        self.assertEqual((p['start'],p['end']),((672,78,336),(1568,65,672)))
        self.assertEqual(p['original_joins'],[[(1286,69,294),(1287,69,294)],[(1534,69,287),(1533,69,287)]])
        self.assertGreater(p['physical_steps'],1900)
        self.assertLess(p['physical_steps'],2040)
        self.assertGreater(p['walkable_feet'],50_000)
        for (x,y,a),(u,v,b) in zip(p['route'],p['route'][1:]):
            self.assertEqual(abs(x-u)+abs(a-b),1)
            self.assertLessEqual(abs(v-y),1)

    def test_old_freight_bed_water_and_resource_preserved(self):
        d,w,new,*_=z.build_terrain()
        self.assertEqual((d,w),z.old.zapdos()[:2])
        self.assertTrue({(x,a) for x,y,a in (set(d)|set(w))}.isdisjoint({(x,a) for x,y,a in new}))
        self.assertEqual(w[1418,64,293],'water')
        self.assertEqual(d[1418,67,293],'spruce_planks')
        self.assertEqual(d[z.old.ZAP_ORE],'clay')
        self.assertTrue(all(v!='water' for v in new.values()))

    def test_exact_disjoint_protected_jobs(self):
        seen=set()
        self.assertEqual(len(self.band),12)
        for k,voxels in self.band.items():
            j=z.old.job_for('zapdos',k,voxels,self.raw)
            coords={(c['cx'],c['cz']) for c in j['chunks']}
            self.assertTrue(seen.isdisjoint(coords))
            seen|=coords
            self.assertLess(len(voxels),41_000)
            self.assertLess(len(coords),35)

    def test_landform_and_nonmandatory_path(self):
        d,w,n,main,(spur,look,*_)=z.build_terrain()
        self.assertEqual(self.proof['shore_overlook'],[1607,67,437])
        self.assertGreater(len(set(spur)-set(main)),55)
        self.assertGreater(len(set(look)-set(main)),22)
        self.assertTrue({'clay','polished_tuff','basalt'}<set(n.values()))
        self.assertEqual(self.proof['status'],'complete_macro_geometry_not_installed')


if __name__=='__main__':
    ReedglassAcceptance.mask=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
