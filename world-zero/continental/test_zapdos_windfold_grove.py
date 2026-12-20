from collections import Counter
from pathlib import Path
from unittest import TestCase,main
from zipfile import ZipFile
import os
from zapdos_windfold_grove import (ECO,OLD,SOURCE,PLANTS,crop,design,digest,input_regions,segment)

class Windfold(TestCase):
    def test_grade_continuity_and_steep_rejection(self):
        heights={(x,z):x for x in range(7) for z in range(7)}
        self.assertEqual(segment(heights,(0,3),(6,3)),[(x,3) for x in range(7)])
        heights.update({(3,z):6 for z in range(7)})
        with self.assertRaises(ValueError):segment(heights,(0,3),(6,3))

    def test_exact_pinned_nature_and_clear_route(self):
        p=[os.environ.get(k) for k in ('WINDFOLD_OLD','WINDFOLD_SOURCE','WINDFOLD_ECO')]
        if not all(p):self.skipTest('Exact geometry three archives not supplied')
        a,b,c=(Path(x) for x in p)
        self.assertEqual(tuple(digest(x.read_bytes()) for x in (a,b,c)),(OLD,SOURCE,ECO))
        with ZipFile(a) as old,ZipFile(b) as source,ZipFile(c) as current:
            world,_=crop(input_regions(old,current,source))
        add,materials,proof=design(world)
        self.assertEqual((len(add),len(materials)),(9059,846))
        self.assertEqual(proof['detachedLeavesPruned'],3)
        self.assertEqual((proof['routeSteps'],proof['routeTotalClimb']),(291,27))
        self.assertEqual(len(proof['treeForms']),46)
        self.assertEqual(Counter(r['architecture'] for r in proof['treeForms']),{'flag':17,'tall':15,'fork':14})
        self.assertEqual(sum(k in PLANTS for k in add.values()),508)
        self.assertTrue(all((x,y+dy,z) not in add for x,y,z in proof['centerLineFeet'] for dy in (0,1,2)))
        self.assertTrue(all(materials.get((x,y-1,z),world.get((x,y-1,z)))=='minecraft:moss_block'
                            for (x,y,z),m in add.items() if m in PLANTS))

if __name__=='__main__':main()
