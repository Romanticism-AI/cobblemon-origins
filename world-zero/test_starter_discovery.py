import json
import os
from pathlib import Path
import unittest

from starter_discovery import bind, build

MANIFEST=os.environ.get('ORIGINS_SURVEY_COMPOSITION')
ARTICUNO=os.environ.get('ORIGINS_SURVEY_ARTICUNO')


class DiscoveryTests(unittest.TestCase):
    def test_inert_default(self):
        self.assertEqual(build()['tick'],'return 0\n')
        self.assertEqual(set(build()),{'load','tick'})

    @unittest.skipUnless(MANIFEST and ARTICUNO,'Need verified three-realm QA terrain')
    def test_exact_footholds_and_no_replay_or_cross_realm(self):
        manifest=Path(MANIFEST)
        sites=bind(json.loads(manifest.read_text()),manifest.parent,Path(ARTICUNO))
        pack=build(sites)
        self.assertEqual(set(sites),{'articuno','zapdos','moltres'})
        for i,r in enumerate(sites,1):
            with self.subTest(r=r):
                state=f'owxd_r{i}'
                route=pack[f'player/{r}']
                self.assertIn(f'gamemode=adventure,scores={{owz_realm={i}}}',pack['tick'])
                self.assertIn(f'#{r} owxd_gate matches 1',pack['tick'])
                self.assertIn('if dimension minecraft:overworld',pack['tick'])
                for step,dest,index,n in ((0,'start',0,1),(1,'mid',1,2),(2,'end',2,3),(3,'return',0,4)):
                    line=next(l for l in route.splitlines() if l.endswith(f':{dest}/{r}'))
                    self.assertIn(f'{state} matches {step}',line)
                    x,y,z=sites[r]['points'][index]
                    self.assertIn(f'x={x+.5},y={y},z={z+.5},distance=..0.79',line)
                    for off,block in zip((-1,0,1),sites[r]['voxels'][index]):
                        self.assertIn(f'if block {x} {y+off} {z} minecraft:{block}',line)
                    proof=pack[f'{dest}/{r}']
                    self.assertTrue(proof.startswith(f'scoreboard players set @s {state} {n}\n'))
                self.assertIn(f'{state} matches 1..3',next(l for l in route.splitlines() if l.endswith(f':reset/{r}')))
                self.assertIn(f'{state} matches 4',next(l for l in route.splitlines() if l.endswith(f':handoff/{r}')))
                self.assertIn(f'#{r} owsr_gate matches 1',route)
        self.assertNotRegex('\n'.join(pack.values()),r'\b(?:owzc_xp|owzc_level|give|loot|xp|teleport|setblock)\b')
        self.assertTrue(pack['tick'].strip().endswith('owxd_route 0'))

    @unittest.skipUnless(MANIFEST and ARTICUNO,'Need verified three-realm QA terrain')
    def test_reject_changed_geometry_hash(self):
        p=Path(MANIFEST)
        manifest=json.loads(p.read_text())
        manifest['districts'][0]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'geography changed'):
            bind(manifest,p.parent,Path(ARTICUNO))


if __name__=='__main__':
    unittest.main()
