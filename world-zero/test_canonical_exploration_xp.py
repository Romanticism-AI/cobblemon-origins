from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import unittest
from zipfile import ZipFile
from canonical_exploration_xp import build,binding,write,CURVE,LEDGER,GATE

MANIFEST=os.getenv('ORIGINS_EXPEDITION_MANIFEST')


class Expedition(unittest.TestCase):
    def test_missing_binding_has_no_progression_hook(self):
        f=build()
        self.assertEqual({'load','tick'},set(f))
        self.assertEqual('return 0\n',f['tick'])
        self.assertNotIn('owzp_xp',''.join(f.values()))

    def test_geometry_fixture_cannot_activate(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'manifest.json'
            path.write_text(json.dumps({'schema':'origins/canonical-starter-room-contract/1',
                         'rooms':{'moraine':{'publicActivation':False,'reviewedGeometry':False}}}))
            with self.assertRaises(ValueError):build(path)

    @unittest.skipUnless(MANIFEST,'set ORIGINS_EXPEDITION_MANIFEST to exact assembled room manifest')
    def test_bound_waypoints_have_physical_preconditions_and_exact_progression(self):
        p=Path(MANIFEST)
        f=build(p)
        self.assertIn(f'#survey {GATE} 0',f['load'])
        self.assertNotIn(LEDGER,f['operator/disarm'])
        self.assertNotIn(LEDGER+' 0',f['load'])
        self.assertEqual(21,len([k for k in f if k.startswith('waypoint/')]))
        commands=''.join(f.values())
        for bad in ('trigger','forceload',' tp ',' summon ','give @','loot ','ocs_','experience add','owzc_'):
            self.assertNotIn(bad,commands)
        for realm,stops in binding(p):
            self.assertEqual(['prepare','test','combine','prepare','test','combine','return'],
                             [m['stop'] for m in stops])
            tips=f[f'guide/{realm}']
            self.assertEqual(tips.count('Reconnaissance only.'),7)
            self.assertNotIn('scoreboard players set',tips)
            self.assertNotIn(':waypoint/',tips)
            for i,m in enumerate(stops,1):
                old=i+2
                fn=f[f'waypoint/{realm}/{i}']
                x,y,z=m['feet']
                self.assertIn(f'{x}, {y}, {z}',tips)
                self.assertIn(f'owzp_xp matches {CURVE[old-1]}',tips)
                self.assertIn(f'loaded {x} {y} {z}',fn)
                self.assertIn(f'block {x} {y-1} {z} ',fn)
                self.assertIn(f'block {x} {y+1} {z} minecraft:air',fn)
                self.assertIn(f'owpa_home matches {realm}',fn)
                self.assertIn(f'owz_realm matches {realm}',fn)
                self.assertIn(f'owxw_r{realm} matches 4',fn)
                self.assertIn('owxw_xp_step=3',fn)
                self.assertIn('OnGround:1b,DeathTime:0s',fn)
                self.assertIn(f'owzp_lv matches {old}',fn)
                self.assertIn(f'owzp_xp matches {CURVE[old-1]}',fn)
                self.assertIn(f'{LEDGER} matches {i-1}',fn)
                self.assertLess(fn.index(f'{LEDGER} {i}\n'), fn.index(f'owzp_xp {CURVE[old]}\n'))
                self.assertIn(f'owzp_lv {old+1}\n',fn)
                self.assertEqual(1,fn.count('players add @s owzp_pt 1'))
                self.assertIn('No es victoria de mazmorra.',fn)
        self.assertNotIn('owzp_lv 11',commands)
        with TemporaryDirectory() as d:
            out=Path(d)/'bound.zip'
            write(p,out)
            with ZipFile(out) as z:
                receipt=json.loads(z.read('origins-survey-progression.json'))
                self.assertFalse(receipt['armed_on_load'])
                self.assertFalse(receipt['guardian_victory'])
                self.assertFalse(receipt['player_tested'])

if __name__=='__main__':unittest.main()
