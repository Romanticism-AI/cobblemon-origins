import os
from pathlib import Path
import unittest
import stormlee_terrain as z

class StormleeTerrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=os.getenv('STORMLEE_ARCHITECTURE')
        cls.d=z.generate(z.load_art(Path(path) if path else None))
        cls.reached=z.walk(cls.d)
        cls.at=staticmethod(z.access(cls.d))

    def test_isolated_realm_and_respawn_pad(self):
        d=self.d
        self.assertEqual((d['width'],d['depth']),(320,248))
        self.assertTrue(all(r=={'status':'planned'} for r in d['realms'].values()))
        self.assertEqual(d['sandbox_arrival']['anchor'],[132,88,113])
        self.assertEqual(d['sandbox_arrival']['status'],'isolated_architecture' if d['authored_architecture'] else 'terrain_only')
        for x in range(131,134):
            for a in range(112,115):
                self.assertNotIn(self.at(x,87,a),z.AIRLIKE|{'water'})
                for h in range(88,92):self.assertIn(self.at(x,h,a),z.AIRLIKE,(x,h,a))

    def test_no_portal_jump_southeast_to_trade(self):
        for k,route in self.d['routes'].items():
            bad=[(x,z,h) for x,z,h in route if (x,h+1,z) not in self.reached]
            self.assertFalse(bad,k)
        for k,v in self.d['sites'].items():
            point=v['x'],v['feet_y'],v['z']
            self.assertIn(point,self.reached,k)
        self.assertIn((145,88,121),self.reached)
        self.assertGreaterEqual(self.reached[249,81,172],165)
        for c in self.d['cameras']:self.assertIn(tuple(c['feet']),self.reached,c['label'])

    def test_water_braids_and_natural_barriers(self):
        d=self.d
        ground=d['terrain']
        for thread,start,end in [(z.PRIMARY,0,247),(z.SECONDARY,68,213)]:
            waters=[ground[j][round(z.linear(thread,j)[0])][2] for j in range(start,end+1)]
            self.assertTrue(all(w is not None for w in waters))
            self.assertTrue(all(a>=b for a,b in zip(waters,waters[1:])))
        self.assertGreater(ground[113][109][0]-ground[113][185][0],15)
        self.assertTrue(any(c[1]=='basalt' for row in ground for c in row))
        self.assertTrue(any(c[1]=='mud' for row in ground for c in row))
        covered=d['emerged_wet_crossings']
        self.assertEqual(covered,[187,188,189,190,191,192,214,215,216,217,218])
        self.assertEqual(self.at(189,76,157),'spruce_planks')
        self.assertEqual(self.at(216,76,157),'spruce_planks')
        self.assertEqual(self.at(201,76,157),'gravel')

    def test_export_fits_verified_sandbox_envelope(self):
        sysmod=__import__('sys')
        sysmod.path.insert(0,str(Path(__file__).resolve().parents[1]))
        try:
            from export_minecraft import read_plan,compile_pack
        except ImportError:
            self.skipTest('Central exporter not next to isolated module; test after integration.')
        assert not any(v['status']=='built' for v in self.d['realms'].values())
        # Geometry-only disposable test plan. Never attach its dormant realm labels to runtime installation.
        plan=read_plan({k:v for k,v in self.d.items() if k!='realms'})
        payload,report=compile_pack(plan)
        self.assertEqual(report['terrain_columns'],79360)
        self.assertEqual(report['chunk_count'],320)
        self.assertTrue(payload)

if __name__=='__main__':unittest.main()
