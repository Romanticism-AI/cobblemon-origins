import json,os,unittest
from pathlib import Path
from summarize_stage33_stock_balance import build,canonical,digest
from study_fulgar_stock_counterplay import PARTNERS
from study_stage33_guardian_identity_candidates import DRAFTS,FIXED_GUARDIAN_ONLY
from study_reedglass_poliwag_stage33 import VARIANTS
PIN='f4bc414091a14dfd23b0aabfdf245b865382ed289ef084a7d99d716d8c45506b'
class Balance(unittest.TestCase):
    def setUp(self):
        self.raw=Path(__file__).with_name('stage33-stock-guardian-balance-evidence.json').read_bytes();self.assertEqual(digest(self.raw),PIN);self.doc=json.loads(self.raw)
    def test_compact_exact_and_boundary(self):
        self.assertFalse(self.doc['approved']);self.assertFalse(self.doc['activation']);self.assertFalse(self.doc['actualNativeClient'])
        self.assertEqual(sum(r['trials'] for f in self.doc['reports'].values() for r in f['summary']),55968)
        self.assertEqual(len(DRAFTS),8);self.assertEqual(len(PARTNERS),12)
        self.assertEqual(FIXED_GUARDIAN_ONLY,{'dragonrage','sonicboom'})
        self.assertTrue(any(x[0]=='L3-damp-bubble-water-sport-opening' for x in VARIANTS))
        facts={x['move']:x for x in self.doc['nativeFixedDamageFacts']}
        self.assertEqual(facts['dragonrage']['fixedDamage'],40);self.assertEqual(facts['sonicboom']['fixedDamage'],20)
        self.assertEqual({x['root'] for x in facts['dragonrage']['roots']},{'F063','F068','F072'})
        self.assertEqual(facts['sonicboom']['roots'][0]['root'],'F009')
        for f in self.doc['reports'].values():
            self.assertGreaterEqual(f['seedsPerCell'],32);self.assertEqual(f['lastSeed']-f['firstSeed']+1,f['seedsPerCell'])
            self.assertTrue(all(0<=r['humanWins']<=r['trials'] for r in f['summary']))
    @unittest.skipUnless(os.getenv('ORIGINS_STAGE33_ENGINE_REPORTS'),'raw native-engine reports not supplied')
    def test_independent_compact_rebuild(self):
        self.assertEqual(canonical(build(Path(os.environ['ORIGINS_STAGE33_ENGINE_REPORTS']))),self.raw)
if __name__=='__main__':unittest.main()
