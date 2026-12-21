import json,os,unittest
from pathlib import Path
from check_31db_existing_scenario_witnesses import compare,LATER,BASE,sha
from verify_guardian_multi_full_map import MAPS
REPORT=Path(__file__).with_name('31db-existing-guardian-witness-comparison.json')
class LaterCompare(unittest.TestCase):
    def test_exact_report(self):
        raw=REPORT.read_bytes();p=json.loads(raw)
        self.assertEqual('6843965103732e6bb01e979489cb5345a9fbd9d3bb176f8fc7a08577d81c2ee6',sha(raw))
        self.assertEqual((BASE,LATER),(p['priorMapSha256'],p['laterMapSha256']))
        self.assertEqual(55,p['regionCount']);self.assertEqual(5,len(p['changedRegions']))
        self.assertEqual(1439,sum(r['unchanged'] for r in p['sites']))
        self.assertTrue(all(r['regionBytesIdentical'] and not r['differences'] for r in p['sites']))
        self.assertEqual(LATER,MAPS['V3-PHYSICAL-COMMERCIAL'])
        self.assertNotEqual(LATER,BASE)
        self.assertTrue(p['explicitSeparateApprovalRequired'])
        self.assertFalse(p['approval']);self.assertFalse(p['repinned']);self.assertFalse(p['activation'])
    def test_optional_raw(self):
        if not all(os.getenv(x) for x in ('ORIGINS_MAP02C_COMPARE','ORIGINS_MAP31DB_COMPARE')):
            self.skipTest('exact independent archives required')
        a,b=(Path(os.environ[x]) for x in ('ORIGINS_MAP02C_COMPARE','ORIGINS_MAP31DB_COMPARE'))
        self.assertEqual(json.loads(REPORT.read_bytes()),compare(a,b))
if __name__=='__main__':unittest.main()
