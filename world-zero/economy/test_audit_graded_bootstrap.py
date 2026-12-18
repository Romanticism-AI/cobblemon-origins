import os
from pathlib import Path
import unittest
from audit_graded_bootstrap import audit,q1_bootstrap

class GradedGraphTest(unittest.TestCase):
    def test_bootstrap_empty_and_physical_residual(self):
        for cut,cost,gain in ((3,2,9),(3,2,8),(3,3,10)):
            self.assertEqual(q1_bootstrap(0,cut,cost,gain,1),[(0,0,0,'needs real reserve')])
            self.assertEqual(q1_bootstrap(1,cut,cost,gain,1),[(0,1,0,'needs real reserve')])
            self.assertEqual(q1_bootstrap(2,cut,cost,gain,1),[(0,2,0,'needs real reserve')])
            self.assertEqual(q1_bootstrap(12,cut,cost,gain,1),[(4,0,4-cost,gain)])
    def test_exact_live_source_graph(self):
        r=audit(*(Path(os.environ[k]) for k in ('ORIGINS_EVIDENCE_ROOT','ORIGINS_COOK','ORIGINS_GAUGE')))
        self.assertTrue(r['no_authored_gold_tender'])
        self.assertEqual(r['meltwater_cook_exact_private']['direct_debit'],2)
        self.assertEqual(r['meltwater_cook_exact_private']['water_breathing_seconds'],10)
        self.assertEqual(r['alchemist_split_gauge_exact_private']['Q2']['slow_falling_seconds'],12)
        for key,child in (('cistern_fitting','blackglass_rivet'),('reedlock_poultice','stormfern_wrap')):
            top=r['ordinary_workshop_outputs'][key]['Q3']
            self.assertIn([child,3],top['ordered_paid_crafts'])
            self.assertEqual(sum(i[0]==key for i in top['ordered_paid_crafts']),4)
            self.assertEqual(top['ordered_paid_crafts'][-1],[key,3])
        for row in r['uninterrupted_paid_q1_wear_cycles'].values():
            self.assertEqual(row['raw_units_from_actual_cuts']-row['raw_units_spent'],row['final_real_raw_reserve'])
            self.assertEqual(row['traced_paid_cycles'],24)

if __name__=='__main__': unittest.main()
