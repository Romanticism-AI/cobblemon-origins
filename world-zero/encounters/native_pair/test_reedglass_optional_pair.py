"""Exact witness-derived regression; raw archive verification when supplied."""
import json,os,unittest
from pathlib import Path
from verify_reedglass_optional_pair import geometry,proof,sha,GUARD,SUPPORT,FIRST,SECOND,COMBINE,RETURN
D=Path(__file__).with_name('reedglass-optional-pair-02c.json')
class ReedglassOptionalPair(unittest.TestCase):
    def setUp(self):
        self.raw=D.read_bytes();self.doc=json.loads(self.raw)
        self.samples={tuple(x[:3]):x[3] for x in self.doc['witnesses']}
    def test_reconstruction(self):
        self.assertEqual('0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907',sha(self.raw))
        self.assertEqual(225,len(self.samples))
        result=json.loads(json.dumps(geometry(self.samples.get)))
        for k,v in result.items():self.assertEqual(v,self.doc[k])
        self.assertTrue(self.doc['canonicalSoloUnchanged'])
        self.assertFalse(self.doc['approval']);self.assertFalse(self.doc['activation'])
        self.assertEqual(1,self.doc['canonicalPartyMinimum']);self.assertEqual(2,self.doc['draftPartyMinimum'])
    def test_blocked_support_and_player(self):
        for p in (SUPPORT,FIRST,SECOND,COMBINE,RETURN,GUARD):
            data=dict(self.samples);data[p]='minecraft:water'
            with self.assertRaises(ValueError):geometry(data.get)
    def test_missing_support(self):
        data=dict(self.samples);data.pop((SUPPORT[0],SUPPORT[1]-1,SUPPORT[2]))
        with self.assertRaises(ValueError):geometry(data.get)
    def test_exact_archive(self):
        if not all(os.getenv(k) for k in ('ORIGINS_REEDGLASS_OPTIONAL_MAP','ORIGINS_CANONICAL_CATALOG','ORIGINS_COBBLEMON_JAR')):
            self.skipTest('explicit exact raw native map and native data required')
        p=proof(*(Path(os.environ[k]) for k in ('ORIGINS_REEDGLASS_OPTIONAL_MAP','ORIGINS_CANONICAL_CATALOG','ORIGINS_COBBLEMON_JAR')))
        self.assertEqual(self.doc,json.loads(json.dumps(p)))
if __name__=='__main__':unittest.main()
