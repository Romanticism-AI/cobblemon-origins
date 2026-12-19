from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import private_priest_aid as aid


class Field(unittest.TestCase):
    def setUp(self):
        with TemporaryDirectory() as d:
            p = Path(d) / 'fixture'
            p.write_bytes(b'unit test source')
            # Substitute only the input digest for compiler tests. No world or runtime proof.
            with patch.object(aid, 'PROOF', aid.sha256(p.read_bytes()).hexdigest()):
                self.field = aid.build(p, frostpine_field=True)
                self.court = aid.build(p)
                with self.assertRaisesRegex(ValueError,'historical'):
                    aid.build(p,frostpine_field=True,historical_replay=True)

    def fn(self, name, field=True):
        return (self.field if field else self.court)[f'data/{aid.NS}/function/{name}.mcfunction']

    def test_field_has_real_three_way_party_scope(self):
        self.assertIn('x=-1294.5,y=105,z=-446.5,distance=..1.35',self.fn('scope'))
        self.assertIn('origins_canonical_drills:world',self.fn('scope'))
        for requirement in ('gamemode=adventure','owz_entry_safe=0','owpa_home=1','DeathTime:0s'):
            self.assertIn(requirement,self.fn('scope'))
        self.assertIn('canonical_class:court',self.fn('scope',False))
        self.assertNotIn('canonical_class:court',self.fn('scope'))

    def test_witness_before_cast_and_actual_effect_before_cooldown(self):
        witness='origins_canonical_drills:geometry/witness'
        self.assertIn(witness,self.fn('operator/arm'))
        self.assertLess(self.fn('cast').index(witness),self.fn('cast').index('owpy_cool 200'))
        self.assertIn('minecraft:instant_health 1 0 true',self.fn('apply'))
        self.assertLess(self.fn('cast').index('#effect owpy_ok matches 1'),self.fn('cast').index('owpy_cool 200'))
        self.assertIn('owpy_use matches 2 run return 0',self.fn('recipient'))
        self.assertIn('owpy_optdeath = @s owpy_death',self.fn('recipient'))
        self.assertIn('owpy_gate 0',self.fn('load'))
        self.assertEqual(self.fn('apply'),self.fn('apply',False))
