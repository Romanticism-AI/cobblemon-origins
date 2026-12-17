from copy import deepcopy
import unittest

from test_export_minecraft import fixture, wz


def plan_with_sanctuary():
    return {
        'width':320,'depth':256,'base_y':106,
        'terrain':[[[111,'stone_bricks',None] for _ in range(320)] for _ in range(256)],
        'blocks':[],'spawn':[158,116],'spawn_y':112,
        'realms':{
            'articuno':{'status':'built','sanctuary':'Stillwing Sanctuary','anchor':[158,112,116],'yaw':-108,'pitch':-10},
            'zapdos':{'status':'planned'}, 'moltres':{'status':'planned'},
        },
    }


class SanctuaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.authored=plan_with_sanctuary()
        cls.files,cls.report=wz.compile_pack(wz.read_plan(cls.authored))

    def fn(self,name):
        return self.files[f'data/origins_zero/function/{name}.mcfunction']

    def test_exact_articuno_first_arrival(self):
        self.assertIn('/trigger owz_realm_pick set 10',self.fn('realm/menu'))
        self.assertNotIn('/trigger owz_realm_pick set 20',self.fn('realm/menu'))
        self.assertNotIn('/trigger owz_realm_pick set 30',self.fn('realm/menu'))
        for realm in ('zapdos','moltres'):
            p=self.fn(f'realm/{realm}/pick')
            self.assertIn('no se ha cambiado',p)
            self.assertNotIn('teleport',p)
            self.assertNotIn('spawnpoint',p)
            self.assertNotIn('owz_realm 1',p)
            self.assertNotIn(f'data/origins_zero/function/realm/{realm}/respawn.mcfunction',self.files)
        p=self.fn('realm/articuno/pick')
        self.assertLess(p.index('realm/articuno/travel'),p.index('owz_realm 1'))
        self.assertIn('execute unless score @s owz_realm matches 0',p)
        self.assertIn('gamemode adventure @s',p)
        t=self.fn('realm/articuno/travel')
        self.assertIn('spawnpoint @s 158 112 116 -108',t)
        self.assertIn('teleport @s 158.5 112 116.5 -108 -10',t)
        self.assertIn('execute in minecraft:overworld',t)
        self.assertIn('setworldspawn -48 300 -48',self.fn('build/finish'))
        self.assertNotIn('setworldspawn 158 112 116',self.fn('build/finish'))
        self.assertIn('gamemode spectator @s',self.fn('realm/neutral'))
        self.assertIn('owz_realm matches 0',self.fn('realm/init'))
        self.assertLess(self.fn('tick').index('owz_state matches 2'),self.fn('tick').index('realm/init'))

    def test_pad_checks_and_death_does_not_reset_unsafe(self):
        checker=self.fn('realm/articuno/safe')
        self.assertIn('unless loaded', checker)
        self.assertEqual(checker.count('stone_bricks'),9)
        self.assertEqual(checker.count('#origins_zero:realm_air'),18)
        r=self.fn('realm/articuno/respawn')
        self.assertIn('unless score @s owz_realm matches 1',r)
        self.assertIn('owz_realm=1,owz_realm_death=1..',self.fn('tick'))
        self.assertIn('Health:0.0f',self.fn('tick'))
        self.assertLess(r.index('blocked_respawn'),r.index('owz_realm_death 0'))
        self.assertNotIn('owz_realm_death 0',self.fn('realm/blocked_respawn'))
        self.assertNotIn('owz_realm 0',self.fn('realm/blocked_respawn'))
        self.assertTrue(self.fn('realm/blocked_respawn').strip().endswith('return 0'))
        self.assertTrue(self.fn('realm/failed_pick').strip().endswith('return 0'))

    def test_landing_guard_is_bounded_by_realm_dimension_and_distance(self):
        self.assertIn('objectives add owz_entry_safe dummy',self.fn('load'))
        self.assertIn('players add @a owz_entry_safe 0',self.fn('tick'))
        self.assertIn('players set @s owz_entry_safe 80',self.fn('realm/arrived'))
        self.assertIn('unless dimension minecraft:overworld',self.fn('realm/articuno/protect'))
        self.assertIn('distance=..7,gamemode=adventure',self.fn('realm/articuno/protect'))
        self.assertIn('players set @s owz_entry_safe 0',self.fn('realm/neutral'))
        self.assertIn('owz_entry_safe=1..',self.fn('tick'))
        self.assertIn('doMobSpawning false',self.fn('build/finish'))

    def test_malformed_or_unsafe_authoring_fails_closed(self):
        for material,y in [('water',111),('stone_brick_slab',111),('stone',112),('torch',113)]:
            with self.subTest(material=material,y=y):
                obj={**self.authored,'blocks':[[157,y,115,material]]}
                with self.assertRaises(ValueError): wz.read_plan(obj)
        obj={**self.authored,'realms':deepcopy(self.authored['realms'])}
        obj['realms']['zapdos']['anchor']=[120,112,90]
        with self.assertRaisesRegex(ValueError,'planned realm'):wz.read_plan(obj)

    def test_windowed_forceload_never_exceeds_vanilla_limit(self):
        self.assertEqual(self.report['chunk_count'],320)
        self.assertEqual(self.report['load_windows'],3)
        self.assertEqual(self.report['max_forceload_chunks'],120)
        self.assertIn('window/preflight/1',self.fn('build/preflight'))
        self.assertIn('window/preflight/2',self.fn('build/preflight/1'))
        self.assertIn('window/build/0',self.fn('build/preflight/2'))
        self.assertTrue(self.fn('build/reject/0').strip().endswith('return 0'))
        for path,data in self.files.items():
            for line in data.splitlines():
                if 'forceload add ' not in line: continue
                coords=tuple(map(int,line.split('forceload add ',-1)[1].split()))
                self.assertIn(len(coords),(2,4),(path,line))
                if len(coords)==4:
                    x1,z1,x2,z2=coords
                    self.assertLessEqual((x2//16-x1//16+1)*(z2//16-z1//16+1),128,(path,line))
        self.assertEqual(self.report['realms']['articuno']['anchor'],(158,112,116))

    def test_preview_without_realm_schema_stays_compatible(self):
        files,report=wz.compile_pack(wz.read_plan(fixture()))
        self.assertIsNone(report['realms'])
        self.assertNotIn('owz_realm',files['data/origins_zero/function/load.mcfunction'])
        self.assertIn('setworldspawn 8 65 7',files['data/origins_zero/function/build/finish.mcfunction'])

if __name__=='__main__': unittest.main()
