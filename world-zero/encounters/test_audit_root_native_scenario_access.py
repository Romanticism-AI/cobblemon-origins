"""Pure exact allowlist and metadata-semantic regression."""
import json,os,tempfile,unittest
from pathlib import Path
from audit_root_native_scenario_access import audit,compact,semantic_digest,sha
MANIFEST=Path(__file__).with_name('native_pair')/'limited-root-scenario-allowlist.json'
class AccessTest(unittest.TestCase):
    def setUp(self):
        self.raw=MANIFEST.read_bytes();self.doc=json.loads(self.raw)
    def test_only_two_blocked(self):
        self.assertEqual('9384c862602846a6cd4e507241654ba938317e657eaad8e4fd8a3c72164e9d3a',sha(self.raw))
        self.assertEqual(90,len(self.doc['rows']))
        self.assertEqual(90,len({r['root'] for r in self.doc['rows']}))
        self.assertEqual(['F003','F007'],[r['root'] for r in self.doc['rows'] if r['naturalNoDamageThrough10']])
        self.assertEqual([('F003',5),('F007',2)],[(r['root'],r['currentPp']) for r in self.doc['proposals']])
        self.assertFalse(self.doc['actualApproval']);self.assertFalse(self.doc['actualNativeRuntime'])
    def test_conditional_damage_not_eligible(self):
        r={x['root']:x for x in self.doc['rows']}
        for root in ('F025','F046','F069','F082'):
            self.assertFalse(r[root]['naturalNoDamageThrough10'])
            self.assertIn(1,r[root]['noOrdinaryDirectAt'])
        self.assertEqual(list(range(1,11)),r['F046']['noOrdinaryDirectAt'])
        for root in ('F025','F069'):self.assertNotIn(8,r[root]['noOrdinaryDirectAt'])
        self.assertNotIn(9,r['F082']['noOrdinaryDirectAt'])
    def test_exact_optional(self):
        if not all(os.getenv(k) for k in ('ORIGINS_CANONICAL_CATALOG','ORIGINS_COBBLEMON_JAR')):
            self.skipTest('exact root/native inputs explicitly supplied only')
        a=audit(Path(os.environ['ORIGINS_CANONICAL_CATALOG']),Path(os.environ['ORIGINS_COBBLEMON_JAR']),'node')
        self.assertEqual(self.doc['auditSemanticSha256'],semantic_digest(a))
        raw=json.dumps(a,indent=2,sort_keys=True).encode()+b'\n'
        out=json.loads(compact(a,raw));out.pop('fullAuditSha256')
        expected=dict(self.doc);expected.pop('fullAuditSha256')
        self.assertEqual(expected,out)
if __name__=='__main__':unittest.main()
