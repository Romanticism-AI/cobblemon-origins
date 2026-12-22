"""Independent exact candidate data, no native activation."""
import json,unittest
from hashlib import sha256
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def digest(raw):return sha256(raw).hexdigest()
class Review(unittest.TestCase):
    def test_exact_distinct_profile_and_broad_evidence(self):
        loc=Path(__file__).parent
        raw=(loc/'reedglass-stage33-reed-current-profile-review.json').read_bytes()
        self.assertEqual(digest(raw),'1ae6190e737c56d6135de77685550759c3fb5004dbfb7aa3ef36ad18534a38f8')
        d=json.loads(raw)
        geo=(loc/'reedglass-optional-pair-31db-stage33.json').read_bytes()
        self.assertEqual(digest(geo),d['historicalPairGeometryManifestSha256'])
        old=json.loads(geo)['physicalRows'][0]
        self.assertEqual(len(old['witnesses']),225)
        self.assertEqual([x['seat'] for x in d['profile']],[old['guardian'],old['support']])
        self.assertEqual([x['species'] for x in d['profile']],['cobblemon:poliwag','cobblemon:lotad'])
        self.assertEqual([x['level'] for x in d['profile']],[3,2])
        self.assertEqual([x['ability'] for x in d['profile']],['damp','raindish'])
        self.assertEqual([x['moves'] for x in d['profile']],[[['bubble',30],['watersport',15]],[['astonish',15]]])
        self.assertEqual(old['guardianSpecimen']['ability'],'waterabsorb')
        self.assertEqual(old['supportSpecimen']['species'],'cobblemon:poliwag')
        for k in ('approval','activation','operatorAuthority','actualNativeServer','actualNativeBattle','actualNativeClient'):self.assertIs(d[k],False)
        self.assertIs(d['requiresSeparateApproval'],True);self.assertIs(d['canonicalSoloUnchanged'],True)
        evidence=(ROOT/'qa/evidence/Dec22-Stage33-Reedglass-Broad-Root-Coverage-Offline.json').read_bytes()
        self.assertEqual(digest(evidence),d['candidateProofSha256'])
        j=json.loads(evidence)
        candidate='reed-current-l3-l2-lotad'
        one,two=[x['variants'][candidate] for x in j['studyBlocks'] if candidate in x['variants']]
        for row,n,w in ((one,1824,1680),(two,3648,3339)):
            self.assertEqual(row['tested'],n);self.assertEqual(row['bothDirectAndWon'],w)
            self.assertEqual(row['censored'],0);self.assertEqual(len(row['roots']),39)
        for root in two['roots']:
            self.assertEqual(root['positiveRootDamage'],0 if root['root']=='F003' else root['tested'])
        self.assertIs(j['historicalPairBroadBalanceApproved'],False)
        self.assertEqual(j['selectedDistinctDraft'],candidate)
if __name__=='__main__':unittest.main()
