import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from private_priest_aid import build, NS


class Aid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof=Path(os.environ['ORIGINS_ARRIVAL_PROOF'])
        cls.files=build(cls.proof)

    def function(self, name):
        return self.files[f'data/{NS}/function/{name}.mcfunction']

    def test_known_geometry_and_default_off(self):
        with TemporaryDirectory() as d:
            changed=Path(d)/'untrusted.json'
            changed.write_bytes(self.proof.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'court proof'):
                build(changed)
        self.assertIn('owpy_gate 0',self.function('load'))
        self.assertIn('owpy_gate 0',self.function('operator/disarm'))
        self.assertIn('pad/articuno',self.function('operator/arm'))
        self.assertIn('origins_canonical_class:court',self.function('scope'))

    def test_only_current_live_adventure_same_profile_home_at_exact_court(self):
        scope=self.function('scope')
        for proof in ('minecraft:overworld','owz_realm=1','owpa_home=1','owz_entry_safe=0','gamemode=adventure',
                      'DeathTime:0s','OnGround:1b','x=-1175.5,y=116,z=-501.5,distance=..2','eligible/starter_slot_1'):
            self.assertIn(proof,scope)
        self.assertIn('owzp_class matches 5',self.function('cast'))
        self.assertIn('owzp_class matches 5 run return 0',self.function('nonpriest'))
        self.assertIn('unless function '+NS+':scope run function '+NS+':clear',self.function('tick'))

    def test_consent_explicit_withdrawal_session_and_positive_health(self):
        phases = self.function('tick')
        steps = [f'execute as @a[scores={{owpy_use={code}}}] at @s if function {NS}:scope run function {NS}:{action}'
                 for code, action in ((2,'withdraw'), (1,'volunteer'), (3,'cast'))]
        order = [phases.index(s) for s in steps]
        self.assertEqual(order,sorted(order))
        self.assertLess(phases.index(f'run function {NS}:clear'),order[0])
        self.assertLess(order[-1],phases.index(f'run function {NS}:player'))
        self.assertNotIn(':cast',self.function('player'))
        self.assertIn('reset @s owpy_consent',self.function('withdraw'))
        recipient=self.function('recipient')
        for proof in ('owpy_use matches 2 run return 0','owpy_consent matches 1..','owpy_optleft = @s owpy_leave','owpy_optdeath = @s owpy_death',
                      ':nonpriest','owpy_hp matches 1..','owpy_hp < @s owpy_max'):
            self.assertIn(proof,recipient)
        self.assertIn('minecraft.custom:minecraft.leave_game',self.function('load'))
        self.assertIn('owpy_death deathCount',self.function('load'))

    def test_ambiguity_and_wrong_scope_never_apply_heal_or_spend(self):
        cast=self.function('cast')
        apply=self.function('apply')
        self.assertIn('if score #eligible owpy_ok matches 1 as @a[distance=..3,scores={owpy_ready=1}]',cast)
        self.assertIn('More than one wounded volunteer is eligible. No aid was used.',cast)
        self.assertLess(cast.index('unless score #effect owpy_ok matches 1'),cast.index('owpy_cool 200'))
        self.assertLess(apply.index(':recipient'),apply.index('run effect give @s'))
        self.assertEqual(sum(v.count('effect give ') for v in self.files.values()),1)
        self.assertFalse(any(word in ''.join(self.files.values()) for word in
                             ('tag @','damage @','give @a','give @p','experience ','advancement grant',
                              'spawnpokemon',' loot ','owzp_xp','owzp_pt','owad_','teleport @')))


if __name__=='__main__':
    unittest.main()
