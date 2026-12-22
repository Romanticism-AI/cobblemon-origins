"""Exact static evidence linkage; no root activation or native clone."""
import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
LOC=Path(__file__).parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
class Review(unittest.TestCase):
    def test_distinct_lower_native_pair_profiles_and_finite_policy(self):
        evidence=(ROOT/'qa/evidence/Dec22-Stage33-L3-Realm-Pair-Breadth-And-Limited-Access-Offline.json').read_bytes()
        self.assertEqual(sha(evidence),'f19c3754f38ae2d1535230b4366351364dd9375d7b3362a5b1464c9403bb82d4')
        report=json.loads(evidence);geometry=(LOC/'guardian_multi_arenas-full-v3-physical-commercial-stage33.json').read_bytes()
        geom={r['site']:r for r in json.loads(geometry)['physicalRows']}
        for site,name,sha_profile,witness,first,hold in (
            ('moraine','rime-watch','c61e2b2bd527a75de1f69818c0a40f4fac3d435bdc5f9a4e916f94746250c308',139,695,2902),
            ('cinderline','warm-ash','a8d15020b1a15d0037e629ce0363b7e38fab8a320351575032c25b7276323abd',124,613,2398)):
            raw=(LOC/f'{site}-stage33-{name}-profile-review.json').read_bytes();self.assertEqual(sha(raw),sha_profile);j=json.loads(raw)
            self.assertEqual(j['candidateProofSha256'],sha(evidence));self.assertEqual(j['historicalPairGeometryManifestSha256'],sha(geometry))
            self.assertEqual(j['rawNativeWitnesses'],witness)
            self.assertEqual([x['seat'] for x in j['profile']],[geom[site]['guardian'],geom[site]['support']])
            self.assertEqual(j['basis']['firstBothDirectWins'],first);self.assertEqual(j['basis']['holdoutBothDirectWins'],hold)
            self.assertIs(j['requiresSeparateApproval'],True);self.assertIs(j['approval'],False);self.assertIs(j['activation'],False)
        raw=(LOC/'stage33-l3-limited-root-scenario-policy-review.json').read_bytes()
        self.assertEqual(sha(raw),'4d8f8e34d432666c30be489679543ab017ea8185d7ce51e4bb92c24d188dcfa9')
        j=json.loads(raw);self.assertEqual(j['evidenceSha256'],sha(evidence))
        self.assertIs(j['legacyStageArchiveCanQualify'],False);self.assertIs(j['actualNativeSafeCopy'],False);self.assertIs(j['savedMoveMutation'],False)
        self.assertEqual([(r['root'],r['stockTemporary'],r['finiteCharges']) for r in j['rules']],[('F003','tackle',5),('F007','confusion',2)])
        limited=next(b for b in report['blocks'] if b['kind']=='limited-hypothesis')['variants']
        for site,expected in [('reedglass',150),('moraine',149),('cinderline',133)]:
            r=limited[site]['F003-finite-5'];self.assertEqual((r['bothDirectAndWon'],r['tested'],r['roots'][0]['positiveRootDamage']),(expected,192,192))
            self.assertEqual(limited[site]['F003-finite-0']['bothDirectAndWon'],0)
        r=limited['moraine']['F007-finite-2'];self.assertEqual((r['bothDirectAndWon'],r['tested'],r['roots'][0]['positiveRootDamage']),(182,192,192))
if __name__=='__main__':unittest.main()
