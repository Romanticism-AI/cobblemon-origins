import os
from pathlib import Path
from unittest import TestCase
from private_rogue_sidestep import NS,build

class FieldSidestep(TestCase):
    def test_same_movement_on_exact_field_pad(self):
        if 'ORIGINS_ARRIVAL_PROOF' not in os.environ:
            self.skipTest('exact Stillwing arrival fixture required')
        proof=Path(os.environ['ORIGINS_ARRIVAL_PROOF'])
        court=build(proof)
        field=build(proof,frostpine_field=True)
        f=lambda name:field[f'data/{NS}/function/{name}.mcfunction']
        self.assertIn('x=-1294.5,y=105,z=-446.5,distance=..0.12',f('scope'))
        for name in ('scope','operator/arm'):self.assertIn('origins_canonical_drills:world',f(name))
        self.assertIn('origins_canonical_drills:geometry/witness',f('operator/arm'))
        self.assertIn('minecraft:andesite',f('column'))
        for name in ('cast/left','cast/right','path/left','path/right','body','status','load'):
            self.assertEqual(f(name),court[f'data/{NS}/function/{name}.mcfunction'])
