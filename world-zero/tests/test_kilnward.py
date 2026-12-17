import sys
from pathlib import Path
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import ashford_channel as ash
import kilnward_switchbacks as route
import quarry_drifts as quarry
import sparse_world as sparse


class KilnwardTest(unittest.TestCase):
    def test_final_milestone_and_two_optional_departures(self):
        self.assertEqual(route.START,quarry.END)
        self.assertEqual(route.PATH[-1],route.END)
        points={(x,z):y for x,y,z in ash.interpolate(route.PATH)}
        for x,y,z in (route.VIEW_LOOP[0],route.VIEW_LOOP[-1],route.SUMMIT_SIGHT[0]):
            self.assertEqual(points[x,z],y)
        self.assertNotIn((route.SUMMIT_SIGHT[-1][0],route.SUMMIT_SIGHT[-1][2]),points)

    def test_mask_encoding_and_no_liquid_or_gravity_materials(self):
        x,z=-1158,2100
        mask={'moltres':{(x//16,z//16):tuple(1<<x%16 if i==z%16 else 0 for i in range(16))}}
        jobs=route.partition({(x,119,z):'basalt',(x,120,z):'tuff'},'hash',mask)
        self.assertEqual(jobs[0][1:],(1,2))
        for rejected in ('lava','water','powder_snow','sand'):
            with self.subTest(rejected=rejected), self.assertRaisesRegex(ValueError,'stable dry'):
                route.partition({(x,121,z):rejected},'hash',mask)
        self.assertTrue(all(route.kiln_material(a,b,y,101,d,side) in sparse.DRY
                            for a in range(-1178,91,19) for b in range(2098,2470,29)
                            for y in (99,101) for d in (1,5) for side in (-1,1)))

    def test_exact_prior_jobs_reject_substitution_before_parse(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);p=folder/'blackglass_gate.json';p.write_text('{"not":"reviewed"}')
            with self.assertRaisesRegex(ValueError,'16 unchanged Quarry'):
                route.load_quarry(folder,'sha',{})
            self.assertEqual(p.read_text(),'{"not":"reviewed"}')

if __name__=='__main__':unittest.main()
