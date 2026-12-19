from math import floor,dist
import os
from pathlib import Path
from unittest import TestCase
from zipfile import ZipFile
from hunter_midpoint import build,ROOT

class Midpoint(TestCase):
    def test_exact_fixture_changes_hunter_only(self):
        if 'ORIGINS_EXACT_DRILLS' not in os.environ:self.skipTest('exact private Drills fixture not staged')
        base=Path(os.environ['ORIGINS_EXACT_DRILLS'])
        with ZipFile(base) as z: source={k:z.read(k).decode() for k in z.namelist()}
        target=build(base)
        self.assertEqual([k for k in source if source[k]!=target[k]],[ROOT+'role/3.mcfunction'])
        self.assertIn('owad_steps 24',target[ROOT+'role/3.mcfunction'])
        self.assertIn('owad_minimum 13',target[ROOT+'role/3.mcfunction'])
        self.assertIn('owad_cool 180',target[ROOT+'role/3.mcfunction'])
        self.assertIn('owad_power 4',target[ROOT+'role/3.mcfunction'])
        self.assertIn('unless loaded',target[ROOT+'hunter_midpoint/air.mcfunction'])
    def test_midpoint_fixture_is_not_a_baseline_sample(self):
        a=(-1294.5,106.62,-454.9);b=(-1294.5,105.15,-446.5);d=dist(a,b)
        cell=lambda t:tuple(floor(x+(y-x)*t/d) for x,y in zip(a,b))
        self.assertEqual(cell(3.75),(-1295,105,-452))
        self.assertNotIn(cell(3.75),{cell(i/2) for i in range(1,18)})
