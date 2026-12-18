from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
from unittest import TestCase

from canonical_drills import build,verify
from mage_focus_talent_trial import BRANCHES,ROOT,candidate,export


class MageFocusQA(TestCase):
    def test_tactics_vary_range_and_pressure_not_only_numbers(self):
        self.assertGreater(BRANCHES['A']['steps'],18)
        self.assertLess(BRANCHES['A']['power'],3)
        self.assertLess(BRANCHES['B']['steps'],18)
        self.assertGreater(BRANCHES['B']['power'],3)
        self.assertTrue(all(x['recovery']==180 for x in BRANCHES.values()))

    def setUp(self):
        self.path=os.environ.get('ORIGINS_HUNTS')

    def test_private_diff_is_exact_restricted_and_deterministic(self):
        if not self.path:self.skipTest('requires exact approved Frostpine input')
        home=Path(self.path)
        proof,job=[home/('Frostpine-Hollow-'+s+'.json') for s in ('Proof','Sparse-Job')]
        original=build(verify(proof,job),sha256(proof.read_bytes()).hexdigest())
        new=candidate(proof,job)
        changed={k.removeprefix(ROOT) for k in original if new[k]!=original[k]}
        self.assertEqual(changed,{'load.mcfunction','operator/disarm.mcfunction',
                                  'role/4.mcfunction','impact.mcfunction','status.mcfunction'})
        self.assertEqual(new[ROOT+'trace.mcfunction'],original[ROOT+'trace.mcfunction'])
        self.assertIn('scoreboard players set #armed owmft_gate 0',new[ROOT+'load.mcfunction'])
        self.assertIn('score @s owzp_lv matches 2..10',new[ROOT+'mage_focus/eligible.mcfunction'])
        self.assertIn('function origins_canonical_talents:eligible',new[ROOT+'mage_focus/eligible.mcfunction'])
        self.assertIn('owzp_t2 matches 1..2',new[ROOT+'mage_focus/choose.mcfunction'])
        role=new[ROOT+'role/4.mcfunction']
        self.assertLess(role.index('owad_steps 22'),role.index('positioned ^ ^ ^0.5'))
        self.assertLess(role.index('owad_steps 13'),role.index('positioned ^ ^ ^0.5'))
        self.assertGreater(role.index('owmft_pick 0'),role.index('positioned ^ ^ ^0.5'))
        power=[ln for ln in new[ROOT+'impact.mcfunction'].splitlines() if 'owad_power matches 5 ' in ln]
        self.assertEqual(len(power),1)
        self.assertIn('owmft_pick matches 2 if score @s owzp_class matches 4',power[0])
        self.assertIn('type=minecraft:husk,tag=owad.frostpine_dummy',power[0])
        self.assertIn('DeathLootTable:"minecraft:empty"',power[0])
        self.assertNotIn('damage @a',power[0])
        with TemporaryDirectory() as folder:
            first,second=[Path(folder)/(s+'.zip') for s in ('first','second')]
            export(first,proof,job);export(second,proof,job)
            self.assertEqual(first.read_bytes(),second.read_bytes())
