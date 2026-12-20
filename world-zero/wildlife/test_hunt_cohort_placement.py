from collections import Counter
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from hunt_cohort_placement import MATRIX,FIELDS,CLASSES,compile_plan

class CohortPlacement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=os.environ.get('ORIGINS_STAGE_II_CATALOG')
        if not p:raise unittest.SkipTest('Need exact Stage II catalog')
        cls.raw=Path(p).read_bytes()
    def test_roster_and_class_density(self):
        r=compile_plan(self.raw)
        self.assertEqual((106,90),(r['realmFamilyPairs'],r['distinctRoots']))
        self.assertEqual({'proposal':78,'survey':25,'fishing_candidate':1,'rejected_prior_site':2},r['statusCounts'])
        for realm,bands in r['bandClasses'].items():
            for counts in bands.values():self.assertEqual(CLASSES,set(counts))
            self.assertEqual(set(range(1,11)),set(r['levelCounts'][realm]))
        self.assertFalse(r['allCohortsPhysicallySited'] or r['nativeSpawns'] or r['bossesAssigned'])
        self.assertTrue(all(not x['actualSpawnApproved'] and not x['bossOrProgressionGate'] for x in r['cohorts']))
        self.assertEqual(Counter({'Articuno':35,'Zapdos':39,'Moltres':32}),Counter(x['realm'] for x in r['cohorts']))
    def test_missing_duplicate_wrong_realm_level_or_approval(self):
        with MATRIX.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
        for transform in (
            lambda r:r[:-1],lambda r:r+[r[0]],
            lambda r:[dict(r[0],realm='Zapdos')]+r[1:],
            lambda r:[dict(r[0],level='11')]+r[1:],
            lambda r:[dict(r[0],source='survey')]+r[1:],
            lambda r:[dict(x,level='2') if x['realm']=='Articuno' and x['family']=='F008' else x for x in r],
            lambda r:[dict(x,temperament='aggressive') if x['realm']=='Zapdos' and x['family']=='F002' else x for x in r],
        ):
            with self.subTest(transform=transform),TemporaryDirectory() as d:
                p=Path(d)/'changed.tsv'
                with p.open('w') as f:
                    w=csv.DictWriter(f,FIELDS,delimiter='\t');w.writeheader();w.writerows(transform(rows))
                with self.assertRaises(ValueError):compile_plan(self.raw,p)
    def test_wrong_catalog(self):
        with self.assertRaises(ValueError):compile_plan(self.raw+b'\n')
if __name__=='__main__':unittest.main()
