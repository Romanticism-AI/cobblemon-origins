import os
from pathlib import Path
import unittest
from leegrass_private_habitat import BED, NS, STAND, build, verify

class Leegrass(unittest.TestCase):
    def test_early_one_attempt_gates(self):
        x,y,z=BED
        p={'pins':[(*STAND,'moss_block'),*[(a,y,c,'moss_block') for a in range(x-1,x+2) for c in range(z-1,z+2)]]}
        f=build(p)
        root=f'data/{NS}/function/'
        gate=f[root+'eligible.mcfunction']
        for token in ('owz_realm=2','tag=owrh.issued2,','owz_entry_safe=..0','owlg.opt_in'):
            self.assertIn(token,gate)
        for foreign in ('tag=owze.issued,','tag=owrh.issued3,'):
            self.assertNotIn(foreign,gate)
        bed=f[root+'bed.mcfunction']
        self.assertIn('Species:"cobblemon:pidgey"',bed)
        self.assertEqual(bed.count('minecraft:air'),27)
        self.assertLess(bed.index('distance=..8'),bed.index('owlg_spent 1'))
        self.assertLess(bed.index('owlg_spent 1'),bed.index(':native_spawn'))
        self.assertFalse(any('/tags/' in k for k in build(p,stock=True)))
        self.assertNotIn('owzp_lv',gate) # early admitted participant, not a later tier
        self.assertTrue(all(w not in ''.join(f.values()) for w in ('give ', 'damage ', 'kill ', 'teleport ')))

    @unittest.skipUnless(os.getenv('ORIGINS_LEEGRASS_WORKSPACE'),'exact terrain not staged')
    def test_exact_meadow_and_early_approach(self):
        b=Path(os.environ['ORIGINS_LEEGRASS_WORKSPACE'])
        f=b/'origins-stage33-fixtures'
        proof=verify(f/'leegrass-try1/Leegrass-Common-Private.zip',
                     f/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',
                     b/'origins-canonical-approved-trial/catalog.json')
        self.assertEqual(tuple(proof[k] for k in ('bed_buffer','observation_buffer','retreat_steps')), (6,4,13))
        self.assertEqual(proof['stormlee_to_observation_witness_steps'],218)
        self.assertFalse(proof['rushwater_replaced'])

if __name__=='__main__':unittest.main()
