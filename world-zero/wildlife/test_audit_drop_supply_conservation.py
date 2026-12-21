import os
from fractions import Fraction
from pathlib import Path
import unittest
from canonical_drop_tables import Drop
from audit_drop_supply_conservation import joint_basis_points,unit_weights,stack_weights,expectation,tail,scenario,audit

class SupplyConservation(unittest.TestCase):
    def test_independent_joint_exact(self):
        self.assertEqual(joint_basis_points(75,5),dict(none=2375,commonOnly=7125,rareOnly=125,both=375))
        for a in range(1,100):
            for b in range(1,a):
                row=joint_basis_points(a,b)
                self.assertEqual(sum(row.values()),10000)
                self.assertEqual(row['commonOnly']+row['both'],a*100)
                self.assertEqual(row['rareOnly']+row['both'],b*100)
    def test_exact_stack_boundaries(self):
        self.assertEqual(unit_weights((50,50)),[2500,5000,2500])
        self.assertEqual(expectation(unit_weights([75]*10)),Fraction(15,2))
        self.assertEqual(tail(unit_weights((0,100)),1),Fraction(1))
        weights=[0]*66;weights[0]=1;weights[64]=2;weights[65]=3
        self.assertEqual(stack_weights(weights),[1,2,3])
    def test_shared_stock_consolidated_without_merging_rare(self):
        rows=[dict(realm='A',family='F001'),dict(realm='A',family='F002')]
        tables={'F001':(Drop('Water Essence','common_shared',75,1),Drop('Rare One','rare_signature',5,1)),
                'F002':(Drop('Water Essence','common_shared',75,1),Drop('Rare Two','rare_signature',6,1))}
        r=scenario(rows,tables,10)
        self.assertEqual(r['expectedCommonUnits'],15)
        self.assertEqual(r['expectedRareUnits'],1.1)
        self.assertEqual(r['distinctPossibleItemIdentities'],3)
        self.assertEqual(r['maximumEmptyStartingStacks'],3)
        self.assertEqual(r['probabilityExceedsFreeSlotsPercent']['9'],0)
        self.assertTrue(r['exactRollMassConserved'])
        with self.assertRaises(ValueError):scenario([*rows,rows[0]],tables,10)
    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'),'requires exact pinned source')
    def test_exact_source_review_no_activation(self):
        report=audit(Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())
        self.assertEqual((report['canonicalTablesUnchanged'],report['earlyProposalOnlyTables']),(77,13))
        self.assertFalse(report['approvedNewRates'])
        self.assertFalse(report['nativeSpawnsOrRewards'])
        self.assertEqual(len(report['proposedFirst13']),13)
        for realm,v in report['realms'].items():
            self.assertEqual(len(v['threeLevelBands']),3)
            self.assertEqual(len(v['perLevel']),10)
            self.assertEqual(v['wholeProposedCampaign']['cohorts'],{'Articuno':35,'Moltres':32,'Zapdos':39}[realm])
            self.assertTrue(v['wholeProposedCampaign']['exactRollMassConserved'])

if __name__=='__main__':unittest.main()
