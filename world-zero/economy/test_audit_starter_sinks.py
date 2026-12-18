import os
from pathlib import Path
import unittest
from unittest.mock import patch
import audit_starter_sinks as audit

@unittest.skipUnless(os.getenv('ORIGINS_EVIDENCE_ROOT'),'exact canonical evidence required')
class Sinks(unittest.TestCase):
    root=Path(os.environ.get('ORIGINS_EVIDENCE_ROOT',''))
    def test_real_generated_scope_not_market(self):
        summary=audit.regression(self.root)
        self.assertFalse(summary['runtime_executed'])
        self.assertFalse(summary['authored_gold_tender_in_audited_scope'])
        p=summary['recipes']
        self.assertEqual(p['cistern_fitting']['base_materials'],{'blackglass_copper':3})
        self.assertEqual(p['reedlock_poultice']['base_materials'],{'stormfern_fiber':3})
        self.assertTrue(p['frostpine_binding']['dormant_source'])
        self.assertFalse(p['frostpine_binding']['compiled_in_canonical_workshop'])
        wear=summary['repair']
        self.assertEqual([x['wear_per_successful_stock'] for x in wear.values()],[3,3,3])
        self.assertEqual([x['minimum_material_cost'] for x in wear.values()],[2,2,3])
        self.assertEqual(wear['moltres']['net_yield_material_equivalent'],['1/3','1','1'])
        self.assertEqual(summary['moltres_actionable_remaining_uses'],{'Q1':[0,1,2],'Q2':[0],'Q3':[0]})

    def test_drift_cannot_silently_report_old_price(self):
        original=audit.kit.build
        def changed(*a):
            cmds=original(*a)
            cmds['repair']=cmds['repair'].replace('add @s owze_dur 9','add @s owze_dur 8')
            return cmds
        with patch.object(audit.kit,'build',changed), self.assertRaisesRegex(ValueError,'repair economy drift'):
            audit.regression(self.root)
if __name__=='__main__':unittest.main()
