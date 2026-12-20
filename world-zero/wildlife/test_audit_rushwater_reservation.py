from copy import deepcopy
import os
from pathlib import Path
import unittest

from audit_rushwater_reservation import BED, STAND, audit, check, zone
from canonical_stormfern import ANCHORS
from rushwater_private_pilot import NS, build


class Reservation(unittest.TestCase):
    def setUp(self):
        self.pins=[(*p,'tuff') for p in [STAND,*sorted(zone(BED,1,(0,)))]]
        self.nodes=[dict(id=label,host=h,feet=f) for label,h,f in ANCHORS]

    def test_known_reservations(self):
        self.assertEqual(check(self.pins,self.nodes)['profession_protected_voxels'],21)
        bad=deepcopy(self.nodes)
        bad[0]['host']=BED
        with self.assertRaisesRegex(ValueError,'overlap'):
            check(self.pins,bad)
        bad[0]['host']=(933,70,571)
        with self.assertRaisesRegex(ValueError,'clearance zone'):
            check(self.pins,bad)

    def test_runtime_fences_do_not_move_or_discard_any_entity(self):
        functions=build({'pins':self.pins})
        path=f'data/{NS}/function/'
        bed=functions[path+'bed.mcfunction']
        visitors = ('if entity @a[gamemode=!spectator,nbt={DeathTime:0s},'
                    'nbt=!{Health:0.0f},distance=..4]')
        pokemon = 'if entity @e[type=cobblemon:pokemon,distance=..8]'
        for selector, message in ((visitors, 'visitors'), (pokemon, 'occupied')):
            fence = f'{selector} run return run function {NS}:blocked/{message}'
            self.assertLess(bed.index(fence),bed.index('owhr_spent 1'))
        self.assertLess(bed.index('owhr_spent 1'),bed.index(':native_spawn'))
        tick=functions[path+'tick.mcfunction']
        self.assertIn('unless score #armed owca_gate matches 1 run return run function',tick)
        self.assertIn(':operator/disarm',tick)
        self.assertIn('distance=..1.25',functions[path+'eligible.mcfunction'])
        for forbidden in ('tp ', 'teleport ', 'kill ', 'data merge entity ', 'data remove entity '):
            self.assertNotIn(forbidden,''.join(functions.values()))

    @unittest.skipUnless(os.getenv('ORIGINS_RUSHWATER_EVIDENCE'),'exact geometry not staged')
    def test_native_decoded_overlap_audit(self):
        e=Path(os.environ['ORIGINS_RUSHWATER_EVIDENCE'])
        g=e/'reedglass-final'
        result=audit(e,g/'Geometry.zip',g/'Region-Preview-Verification.json')
        self.assertTrue(result['terrain_only'])
        self.assertEqual(result['profession_protected_voxels'],21)


if __name__=='__main__':unittest.main()
