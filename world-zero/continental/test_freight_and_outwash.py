"""Exact geometry/regression tests for both allocated seam footprints."""
from pathlib import Path
from collections import Counter
import gzip
import unittest

import freight_and_outwash as s


class SeamAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(cls.mask.read_bytes())
        cls.z=s.build('zapdos',cls.raw)
        cls.m=s.build('moltres',cls.raw)

    def test_geography_route_and_matched_budget(self):
        z,m=self.z[2],self.m[2]
        self.assertLess(abs(z['through_steps']-m['through_steps']),60)
        for q in (z,m):
            self.assertGreaterEqual(q['through_steps'],215)
            self.assertLessEqual(q['through_steps'],292)
            self.assertGreater(q['connected_feet'],6500)
            d=Counter()
            for (x,y,z),(X,Y,Z) in zip(q['route'],q['route'][1:]):d[X-x,Z-z]+=1
            self.assertGreaterEqual(len(d),3)
            self.assertLess(max(d.values())/sum(d.values()),.9)
            self.assertGreater(q['spur_steps'],100)

    def test_locked_preview_water_is_physically_passable_over_not_under(self):
        dry,water,main,*_=s.zapdos()
        self.assertGreater(len(water),4000)
        self.assertEqual(len(water),len(self.z[1]['source_cells']))
        for x in range(round(s.river(293))-5,round(s.river(293))+6):
            self.assertEqual(water[x,64,293],'water')
            self.assertEqual(dry[x,67,293],'spruce_planks')
            self.assertNotIn((x,68,293),dry)
        zspan=max(z for x,y,z in water)-min(z for x,y,z in water)
        self.assertGreater(zspan,48)
        self.assertFalse(set(water)&set(dry))
        self.assertFalse(any(op[-1]=='water' for chunk in self.z[0]['chunks'] for op in chunk['columns']))
        self.assertNotEqual(s.river(271),s.river(302))

    def test_moltres_is_dry_and_physically_climbing(self):
        dry,wet,main,*_=s.moltres()
        self.assertFalse(wet)
        self.assertFalse(self.m[1]['source_cells'])
        self.assertGreater(self.m[2]['exit'][1]-self.m[2]['entry'][1],15)
        layers={dry[x,y,z] for x,z in [(-1268,601),(-1310,590),(-1350,633)] for y in range(80,140) if (x,y,z) in dry}
        self.assertTrue({'calcite','terracotta','basalt','tuff'}<=layers)
        for r in (self.z[2],self.m[2]):
            self.assertEqual(r['resource_candidate']['status'],'verified_material_not_harvestable')

    def test_disposable_masks_and_waypoints(self):
        self.assertEqual(self.z[0]['mask_sha256'],self.m[0]['mask_sha256'])
        self.assertTrue(self.z[0]['private_test'] and self.m[0]['private_test'])
        self.assertTrue({(v['cx'],v['cz']) for v in self.z[0]['chunks']}.isdisjoint(
                        {(v['cx'],v['cz']) for v in self.m[0]['chunks']}))
        for q in (self.z[0],self.m[0]):
            self.assertLess(len(q['chunks']),64)
            self.assertTrue(all(sum(row[3]-row[2]+1 for row in c['columns'])<=4096 for c in q['chunks']))


if __name__=='__main__':
    import sys
    SeamAcceptance.mask=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
