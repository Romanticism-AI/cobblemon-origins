import json
import os
from pathlib import Path
import unittest
from hashlib import sha256

from canonical_drills import NS,build as base,verify
from front_guard_talent_trial import candidate

PREFIX=f'data/{NS}/function/'


class FrontGuardTalents(unittest.TestCase):
    def setUp(self):
        root=Path(os.environ['ORIGINS_HUNTS'])
        proof=root/'Frostpine-Hollow-Proof.json'
        job=root/'Frostpine-Hollow-Sparse-Job.json'
        self.old=base(verify(proof,job),sha256(proof.read_bytes()).hexdigest())
        self.after=candidate(proof,job)

    def fn(self,key):
        return self.after[PREFIX+key+'.mcfunction']

    def test_private_gate_and_real_talent_eligibility(self):
        self.assertIn('#armed owgt_gate 0',self.fn('load'))
        self.assertIn('#armed owgt_gate 0',self.fn('operator/disarm'))
        self.assertIn('#baked owad_gate matches 1',self.fn('talent/arm'))
        scope=self.fn('talent/eligible')
        for rule in ('#armed owgt_gate matches 1','#baked owad_gate matches 1',
                     'origins_canonical_drills:session','owzp_class matches 1','owzp_lv matches 2..10',
                     'origins_canonical_talents:eligible'):
            self.assertIn(rule,scope)
        self.assertTrue(self.fn('talent/choose').startswith('scoreboard players set @s owgt_pick 0\n'))
        self.assertIn('owzp_t2 matches 1..2',self.fn('talent/choose'))

    def test_a_extends_guard_b_only_changes_recovery_after_success(self):
        file=self.fn('role/1')
        self.assertIn('owgt_pick matches 1 store success score @s owad_valid run effect give @s minecraft:resistance 3 0',file)
        self.assertIn('unless score @s owgt_pick matches 1 store success score @s owad_valid run effect give @s minecraft:resistance 2 0',file)
        self.assertIn('owgt_pick matches 2 if score @s owad_valid matches 1 run scoreboard players set @s owad_cool 160',file)
        self.assertIn('scoreboard players set @s owad_cool 180',file)

    def test_no_other_role_target_or_progression_mutates(self):
        changed={name for name in self.old if self.old[name]!=self.after[name]}
        self.assertEqual(changed,{PREFIX+p+'.mcfunction' for p in ('load','operator/disarm','role/1','status')})
        proof=json.loads(self.after['origins-front-guard-talent-trial.json'])
        self.assertFalse(any(proof[k] for k in ('armed_on_load','touches_points_xp_or_bond',
                                              'native_player_tested','canonical_balance_approved')))
        self.assertTrue(proof['replace_existing_pack_never_coinstall'])
