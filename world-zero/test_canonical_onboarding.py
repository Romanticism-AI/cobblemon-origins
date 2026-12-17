import os
from pathlib import Path
import unittest
from canonical_starter_contracts import BOOTSTRAP_GATE,BOOTSTRAP_LEDGER,bind,build,DEBIT

class Onboarding(unittest.TestCase):
    def test_unbound_pack_has_no_xp_entrypoint(self):
        f=build()
        self.assertFalse(any('onboarding' in k for k in f))
        self.assertNotIn('owzp_xp',''.join(f.values()))

    @unittest.skipUnless(os.getenv('ORIGINS_EVIDENCE_ROOT'),'requires exact reviewed terrain')
    def test_real_transitions_are_ordered_and_capped(self):
        f=build(bind(Path(os.environ['ORIGINS_EVIDENCE_ROOT'])))
        self.assertIn(f'#onboard {BOOTSTRAP_GATE} 0',f['load'])
        self.assertNotIn(BOOTSTRAP_LEDGER,f['tick'])
        self.assertNotIn(BOOTSTRAP_LEDGER,f['operator/disarm_onboarding'])
        self.assertNotIn(f'reset * {BOOTSTRAP_LEDGER}',f['load'])
        for r,realm in enumerate(('articuno','zapdos','moltres'),1):
            self.assertNotIn(BOOTSTRAP_LEDGER,f['cancel/'+realm])
            course=[f['onboarding/'+realm+'/'+str(n)] for n in (1,2,3)]
            for n,fn in enumerate(course,1):
                self.assertNotIn('trigger',fn)
                self.assertIn(f'owpa_home matches {r}',fn)
                self.assertIn('DeathTime:0s',fn)
                self.assertIn(f'owxw_r{r} matches {n+1}',fn)
                self.assertIn(f'{BOOTSTRAP_LEDGER} matches {n-1}',fn)
                self.assertIn(f'owzp_xp matches {n-1}',fn)
                self.assertLess(fn.index(f'{BOOTSTRAP_LEDGER} {n}\n'),fn.index(f'owzp_xp {n}\n'))
                spot=f['onboarding/footing/'+realm+'/'+str(n)]
                self.assertRegex(spot,r'if loaded -?\d+ -?\d+ -?\d+')
                self.assertEqual(2,spot.count('minecraft:air'))
            self.assertIn('owzp_lv 2',course[0])
            self.assertNotIn('owzp_pt 1',course[1])
            self.assertIn('owzp_lv 3',course[2])
            self.assertIn(f'{DEBIT} matches 1',course[2])
            self.assertLess(f['finish/'+realm].index('item modify'),
                            f['finish/'+realm].index(':onboarding/'+realm+'/3'))
            self.assertNotIn(':onboarding/',f['start/'+realm])
        self.assertNotRegex('\n'.join(f.values()),r'owzp_xp (?:4|[5-9]|\d{2,})\b')

if __name__=='__main__':unittest.main()
