import sys
from math import floor
from pathlib import Path
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'continental'))
import moraine_intake_canonical as moraine


class MoraineWayfindingTest(TestCase):
    def test_fixtures_are_material_only_and_preserve_anchor_clearance(self):
        bare=moraine.craft(set(), with_fixtures=False)
        fitted=moraine.craft(set())
        self.assertEqual(set(bare),set(fitted))
        covered={moraine.world(q[:3]) for group in moraine.fixture_design().values() for q in group}
        self.assertEqual({p for p in fitted if fitted[p]!=bare[p]},covered)
        for lx,ly,lz in (
                *moraine.HALLS.values(), *moraine.CONTROLS.values(), moraine.THROAT, moraine.RETURN):
            for dx in (-1,0,1):
                for dz in (-1,0,1):
                    for dy in (-1,0,1,2):
                        p=moraine.world((lx+dx,ly+dy,lz+dz))
                        self.assertEqual(bare.get(p),fitted.get(p))

    def test_all_survey_lamps_have_a_clear_eye_line_from_dry_stands(self):
        fitted=moraine.craft(set())
        for name,fixtures in moraine.fixture_design().items():
            lamps=[p for p in fixtures if p[3]=='sea_lantern']
            self.assertEqual(len(lamps),{'screen_gantries':6,'settling_gauges':6,
                                         'runner_hardware':10,'inspection_return':7}[name])
            for x,y,z,_ in lamps:
                stand_x,stand_y=(
                    (0,0) if name=='screen_gantries' else (0,-2) if name=='settling_gauges'
                    else (x,-3) if name=='runner_hardware' else (28,-3))
                stand_z=47 if name=="runner_hardware" else z
                source=(stand_x+.5,stand_y+1.62,stand_z+.5)
                lamp=(x+.5,y+.5,z+.5)
                self.assertIn(moraine.world((stand_x,stand_y-1,stand_z)),fitted)
                target=moraine.world((x,y,z))
                traversed=[moraine.world(tuple(floor(a+(b-a)*i/128) for a,b in zip(source,lamp)))
                           for i in range(128)]
                self.assertEqual(next((p for p in traversed if p in fitted),None),target,(name,x,y,z))
