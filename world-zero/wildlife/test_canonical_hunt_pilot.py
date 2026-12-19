"""Static boundaries and opt-in exact-geometry smoke checks."""
from pathlib import Path
import os
import unittest

from canonical_hunt_pilot import NS, STAND, TRIAL, build, parser_fixture, verify


class TestPilot(unittest.TestCase):
    def setUp(self):
        x,y,z=TRIAL
        self.pins=[[*STAND,'stone'],*[[a,y,c,'stone'] for a in range(x-1,x+2) for c in range(z-1,z+2)]]
        self.pack=build({'pins':self.pins})

    def function(self,name):
        return self.pack[f'data/{NS}/function/{name}.mcfunction']

    def test_requires_operator_opt_in_issued_realm_nearby_live_actor(self):
        self.assertIn('#pilot owhe_gate 0',self.function('load'))
        text=self.function('eligible')
        for required in ('owca_gate','owhe_gate','owhe_spent','minecraft:overworld','gamemode=adventure',
                         'owxt.issued','owze.issued','owhe.opt_in','owz_realm=1','owz_entry_safe=..0','distance=..1.25','Health:0.0f'):
            self.assertIn(required,text)
        self.assertIn('owhe_request matches 1',self.function('bed'))
        self.assertIn('owhe_request matches 1',self.function('request'))

    def test_each_spawn_route_requires_its_own_issued_tool(self):
        issued=('owze.issued','owrh.issued2','owrh.issued3')
        for realm,tag in enumerate(issued,1):
            compiled=build({'pins':self.pins},realm=realm)
            for name in ('tick','eligible'):
                selector=compiled[f'data/{NS}/function/{name}.mcfunction']
                self.assertIn('tag=owxt.issued,tag='+tag+',tag=owhe.opt_in',selector)
                self.assertIn('owz_realm='+str(realm),selector)
                for foreign in set(issued)-{tag}:
                    self.assertNotIn('tag='+foreign,selector)
        for invalid in (0,4,True,'2'):
            with self.assertRaises(ValueError):
                build({'pins':self.pins},realm=invalid)

    def test_bed_exact_nine_cells_occupancy_and_budget_before_native(self):
        text=self.function('bed')
        self.assertEqual(text.count('run return 0'),2)
        self.assertEqual(text.count('run return run function '+NS+':blocked/terrain'),45)
        self.assertEqual(text.count('minecraft:air'),27)
        call=text.index(':native_spawn')
        for required in ('distance=..4','distance=..8','#pilot owhe_spent 1'):
            self.assertLess(text.index(required),call)
        self.assertNotIn('set #pilot owhe_spent 0',self.function('load')+self.function('operator/disarm'))
        self.assertIn('add #pilot owhe_spent 0',self.function('load'))
        self.assertIn('#pilot owhe_result matches 1',text)
        self.assertEqual(self.function('native_spawn'),'$spawnpokemon $(species) level=3 uncatchable\n')

    def test_retryable_obstructions_explain_denial_without_burning_attempt(self):
        bed=self.function('bed')
        charge=bed.index('scoreboard players set #pilot owhe_spent 1')
        for key,reason in (('terrain','footing changed'),('visitors','visitors to step away'),
                           ('occupied','already near the bed')):
            note=self.function('blocked/'+key)
            self.assertLess(bed.index(':blocked/'+key),charge)
            self.assertIn(reason,note)
            self.assertIn('No attempt was used.',note)
            self.assertTrue(note.endswith('return 0\n'))
            self.assertNotIn('scoreboard',note)
        player=self.function('player')
        self.assertLess(player.index(':request'),player.index('enable @s owhe_request'))
        self.assertIn('DeathTime:0s',self.function('eligible'))

    def test_bed_occupancy_only_counts_living_corporeal_visitors(self):
        bed=self.function('bed')
        guard=next(line for line in bed.splitlines() if 'blocked/visitors' in line)
        self.assertIn('@a[gamemode=!spectator,nbt={DeathTime:0s},nbt=!{Health:0.0f},distance=..4]',guard)
        self.assertNotIn('tag=',guard)
        self.assertNotIn('scores=',guard)
        self.assertLess(bed.index(guard),bed.index('scoreboard players set #pilot owhe_spent 1'))
        self.assertIn('type=cobblemon:pokemon,distance=..8',bed)

    def test_fixture_no_hooks_or_native_commands_and_no_awards(self):
        fixture=parser_fixture(self.pack)
        self.assertFalse(any('tags/function' in p for p in fixture))
        self.assertNotIn('spawnpokemon',''.join(fixture.values()))
        self.assertNotIn('type=cobblemon:pokemon',''.join(fixture.values()))
        live=''.join(v for k,v in self.pack.items() if k.endswith('.mcfunction'))
        for forbidden in ('give ', 'kill ', 'teleport ', 'setblock ', 'loot ', 'damage ', 'advancement grant'):
            self.assertNotIn(forbidden,live)

    def test_rejects_changed_coordinate_or_floor(self):
        self.pins[0][2]+=1
        with self.assertRaises(ValueError):build({'pins':self.pins})
        self.pins[0][2]-=1
        self.pins[0][3]='lava'
        with self.assertRaises(ValueError):build({'pins':self.pins})

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_ROOT'),'exact canonical evidence not staged')
    def test_exact_geometry(self):
        root=Path(os.environ['ORIGINS_CANONICAL_ROOT'])
        catalog=Path(os.environ.get('ORIGINS_CANONICAL_CATALOG',root/'catalog.json'))
        proof=verify(catalog,root/'continent/Continental-Routes.json',root/'hunts')
        self.assertTrue(proof['coordinates_verified'])
        self.assertEqual(len(proof['pins']),10)
        self.assertEqual(proof['pins'][0][:3],list(STAND))
        self.assertTrue(build(proof))


if __name__=='__main__':unittest.main()
