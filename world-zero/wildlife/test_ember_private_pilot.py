import os
from pathlib import Path
import unittest

from ember_private_pilot import BED, NS, STAND, build, verify
from native_spawn_smoke import EMBER_SHA, fixture, proposal_macro
from test_native_spawn_smoke import RecordingConsole


class Ember(unittest.TestCase):
    def test_guard_and_no_cross_realm_replay(self):
        x,y,z=BED
        p={'pins':[(*STAND,'tuff'),*[(i,y,k,'tuff') for i in range(x-1,x+2) for k in range(z-1,z+2)]]}
        f=build(p)
        base=f'data/{NS}/function/'
        body=f[base+'bed.mcfunction']
        self.assertIn('owz_realm=3',f[base+'eligible.mcfunction'])
        self.assertIn('tag=owxt.issued,tag=owrh.issued3',f[base+'eligible.mcfunction'])
        self.assertNotIn('owze.issued',f[base+'eligible.mcfunction'])
        self.assertNotIn('owhr_', ''.join(f.values()))
        self.assertIn('owhb_gate 0',f[base+'load.mcfunction'])
        self.assertLess(body.index('if entity @e[type=cobblemon:pokemon,distance=..8]'),body.index('owhb_spent 1'))
        self.assertLess(body.index('owhb_spent 1'),body.index(':native_spawn'))
        self.assertIn('Species:"cobblemon:numel"',body)
        self.assertEqual(body.count('minecraft:air'),27)
        self.assertFalse(any('/tags/' in name for name in build(p,stock=True)))

    def test_strict_smoke_sequence(self):
        c=RecordingConsole()
        fixture(c,ember=True)
        text='\n'.join(cmd for cmd,_ in c.steps)
        for s in (':native_spawn {species:"numel"}','Level:2,Species:"cobblemon:numel"',
                  'PokemonData:["uncatchable"]','Species:"cobblemon:spearow"'):
            self.assertIn(s,text)
        self.assertEqual(text.count('run function '),1)
        self.assertEqual(text.count('list'),2)

    @unittest.skipUnless(os.getenv('ORIGINS_EMBER_EVIDENCE'),'exact Ember evidence not staged')
    def test_exact_native_geometry_and_pack(self):
        e=Path(os.environ['ORIGINS_EMBER_EVIDENCE'])
        g=e/'reedglass-final'
        p=verify(e/'catalog.json',e/'continent/Continental-Routes.json',e/'hunts',
                 g/'Geometry.zip',g/'Region-Preview-Verification.json')
        self.assertEqual(p['margins'],{'observation': 6,'pocket_path': 6,'old_road': 29,'copper': 44})
        self.assertEqual(p['dry_steps_to_existing_field_junction'],16)
        self.assertFalse(p['native_promotion_authorized'])
        path,macro=proposal_macro(Path(os.environ['ORIGINS_EMBER_OFF_PACK']),EMBER_SHA,NS)
        self.assertEqual(path,f'data/{NS}/function/native_spawn.mcfunction')
        self.assertEqual(macro,b'$spawnpokemon $(species) level=2 uncatchable\n')


if __name__=='__main__':unittest.main()
