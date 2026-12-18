from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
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

    @unittest.skipUnless(MANIFEST, 'set ORIGINS_EXPEDITION_MANIFEST to exact assembled room manifest')
    def test_terminal_fall_does_not_spend_waypoint_or_award_talent_point(self):
        def dry_waypoint(commands, scores, *, health, death_time):
            """Interpret only the signed waypoint subset, not a Minecraft runtime."""
            after = scores.copy()
            for line in commands.splitlines():
                if line == 'execute if entity @s[nbt={Health:0.0f}] run return 0':
                    if health == 0:
                        return after
                elif line.startswith('execute unless entity @s[type='):
                    # Fixture actor is on this waypoint, Adventure and grounded.
                    self.assertIn('OnGround:1b,DeathTime:0s', line)
                    if death_time != 0:
                        return after
                elif match := re.fullmatch(
                    r'execute unless score (@s|#[a-z]+) ([a-z0-9_]+) matches ([0-9.]+) run return 0', line
                ):
                    key, objective, requirement = match.groups()
                    value = after[key, objective]
                    low, *high = requirement.split('..')
                    if value < int(low) or value > int(high[0] if high else low):
                        return after
                elif match := re.fullmatch(r'scoreboard players (set|add) @s ([a-z0-9_]+) (\d+)', line):
                    op, objective, amount = match.groups()
                    key = ('@s', objective)
                    after[key] = int(amount) + (after.get(key, 0) if op == 'add' else 0)
                elif line.startswith(('execute unless dimension minecraft:overworld ',
                                      'execute unless entity @s[x=', 'execute unless loaded ',
                                      'execute unless block ', 'tellraw @s ')):
                    # Valid exact authored dimension, position, chunk and floor fixture.
                    continue
                elif line in ('return 1', 'return 0'):
                    return after
                else:
                    self.fail('Unexpected waypoint instruction: ' + line)
            self.fail('Missing waypoint result')

        guard = 'execute if entity @s[nbt={Health:0.0f}] run return 0\n'
        manifest = Path(MANIFEST)
        functions = build(manifest)
        for realm, stops in binding(manifest):
            for i, _ in enumerate(stops, 1):
                with self.subTest(realm=realm, step=i):
                    old = i + 2
                    fixed = functions[f'waypoint/{realm}/{i}']
                    stock = fixed.replace(guard, '', 1)
                    self.assertEqual(fixed.count(guard), 1)
                    self.assertLess(fixed.index(guard), fixed.index('scoreboard players add @s'))
                    scores = {
                        ('#survey', GATE): 1,
                        ('#armed', 'owca_gate'): 1, ('#armed', 'owpa_gate'): 1,
                        ('@s', 'owpa_home'): realm, ('@s', 'owz_realm'): realm,
                        ('@s', f'owxw_r{realm}'): 4, ('@s', LEDGER): i - 1,
                        ('@s', 'owzp_xp'): CURVE[old - 1], ('@s', 'owzp_lv'): old,
                        ('@s', 'owzp_pt'): old - 1,
                    }
                    # A valid grounded actor immediately after lethal movement, before DeathTime advances.
                    wrongly_credited = dry_waypoint(stock, scores, health=0, death_time=0)
                    self.assertEqual(wrongly_credited['@s', LEDGER], i)
                    self.assertEqual(wrongly_credited['@s', 'owzp_xp'], CURVE[old])
                    self.assertEqual(wrongly_credited['@s', 'owzp_lv'], old + 1)
                    self.assertEqual(wrongly_credited['@s', 'owzp_pt'], old)
                    self.assertEqual(dry_waypoint(fixed, scores, health=0, death_time=0), scores)
                    self.assertEqual(dry_waypoint(fixed, scores, health=0, death_time=1), scores)
                    # Same authored route, with normal protection expired and positive health.
                    self.assertEqual(dry_waypoint(fixed, scores, health=20, death_time=0), wrongly_credited)
                    self.assertEqual(dry_waypoint(fixed, wrongly_credited, health=20, death_time=0), wrongly_credited)

if __name__=='__main__':unittest.main()
