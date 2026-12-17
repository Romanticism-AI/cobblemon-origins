import os
from pathlib import Path
import unittest

from audit_rogue_practice_authority import DUMMY, PREFIX, SPEED, policy
from canonical_drills import build, verify


class RoguePreflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(os.environ['ORIGINS_HUNTS'])
        cls.pack = build(verify(root/'Frostpine-Hollow-Proof.json',root/'Frostpine-Hollow-Sparse-Job.json'))

    def change(self, function, before, after):
        path = PREFIX+function+'.mcfunction'
        edited = dict(self.pack)
        self.assertIn(before,edited[path])
        edited[path] = edited[path].replace(before,after,1)
        return edited

    def test_exact_compiled_policy(self):
        policy(self.pack)

    def test_even_valid_looking_untagged_husk_is_refused_on_damage_branch(self):
        with self.assertRaisesRegex(ValueError,'same|exact checked dummy'):
            policy(self.change('impact','run damage '+DUMMY,'run damage @e[type=minecraft:husk,limit=1]'))

    def test_broader_final_selector_cannot_reuse_fixed_witness(self):
        with self.assertRaisesRegex(ValueError,'exact checked dummy'):
            policy(self.change('impact','run damage '+DUMMY,'run damage @p'))

    def test_secondary_damage_and_unconditional_speed_refused(self):
        with self.assertRaisesRegex(ValueError,'secondary path'):
            policy(self.change('role/2',SPEED,SPEED+'\ndamage @p 2 minecraft:player_attack by @s'))
        with self.assertRaises(ValueError):
            policy(self.change('role/2',SPEED,'effect give @s minecraft:speed 2 0 true'))

    def test_stale_cast_and_cooldown_mutations_refused(self):
        with self.assertRaisesRegex(ValueError,'cooldown'):
            policy(self.change('role/2','scoreboard players set @s owad_cool 180',
                               'scoreboard players set @s owad_cool 0'))
        with self.assertRaisesRegex(ValueError,'authority'):
            policy(self.change('role/2','execute unless function origins_canonical_drills:bound_cast run return 0',
                               'execute unless dimension minecraft:overworld run return 0'))


if __name__ == '__main__':
    unittest.main()
