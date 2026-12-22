import json,os,unittest
from pathlib import Path
from stage33_signature_recipe_index import WORLD,build,mixed_wins,realm_frame,native_carrier_index

class RecipeTests(unittest.TestCase):
    def setUp(self):
        self.catalog=Path(os.environ.get('ORIGINS_CANONICAL_CATALOG','/nonexistent'))
        self.art=(WORLD/'qa/evidence/Stage33-Signature-Item-Display-Review-Offline.json').read_bytes()
        self.craft=(WORLD/'profession_chains.json').read_bytes()
        self.habitat=(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes()
    def test_wait_expected_values(self):
        e=mixed_wins(75,5,4)
        self.assertGreaterEqual(e,20)
        self.assertLess(e,23)
        self.assertGreater(mixed_wins(65,5,5),mixed_wins(75,5,4))
        self.assertGreater(mixed_wins(75,5,4),mixed_wins(75,6,4))
    def test_frame_reservations(self):
        g=json.loads(self.craft)
        a=realm_frame('Articuno','Artisan',2,g);self.assertEqual(a['minimumProfessionTier'],1);self.assertEqual(a['minimumPostCraftReserves']['frostpine_timber'],2)
        z=realm_frame('Zapdos','Blacksmith',5,g);self.assertEqual(z['gradeCap'],1);self.assertEqual(z['minimumPostCraftReserves']['plain_copper_ingot'],1)
        m=realm_frame('Moltres','Artisan',6,g);self.assertEqual(m['minimumPostCraftReserves']['blackglass_copper'],3)
    def test_all_exact_recipes(self):
        if not self.catalog.is_file():self.skipTest('immutable Stage II catalog not supplied')
        raw=self.catalog.read_bytes()
        r=build(raw,self.art,self.craft,self.habitat);self.assertFalse(r['activation'])
        self.assertEqual((r['rootFamilies'],r['namedPieces'],r['resolvedSlots'],r['realmRecipeVariants'],r['variantsWithPhysicalPrimary']),(90,106,102,134,72))
        for row in r['rows']:
            self.assertFalse(row['campaignRequired']);self.assertFalse(row['nativeItemIssued'])
            self.assertGreaterEqual(row['expectedEligibleVictoriesCommonOnly']+0.0001,row['expectedEligibleVictoriesMixed'])
            for v in row['variants']:
                self.assertFalse(v['enabled']);self.assertTrue(v['frameProposal']['reservesAreNonSpent'])
                if v['earliestPhysicalHuntLevel'] is None:self.assertIn('no verified physical primary spawn',v['blockers'][-1] if v['blockers'][-1].startswith('no verified') else ' '.join(v['blockers']))
            if row['role']=='Guardian':
                self.assertTrue(all('Guardian class reserved, not active base class' in v['blockers'] for v in row['variants']))
        self.assertEqual(sum('separateExistingPilot' in v for row in r['rows'] for v in row['variants']),3)
        self.assertEqual(native_carrier_index((json.dumps(r,indent=2,ensure_ascii=False)+'\n').encode()),(WORLD/'equipment/stage33_signature_native_carriers.json').read_bytes())
        with self.assertRaises(ValueError):build(raw,self.art+b' ',self.craft,self.habitat)
if __name__=='__main__':unittest.main()
