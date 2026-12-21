"""Regression guards for exact identity coverage; requires the pinned catalog."""
from copy import deepcopy
import json,os,tempfile,unittest
from pathlib import Path
from audit_coverage import audit,HERE


@unittest.skipUnless(os.environ.get('ORIGINS_ART_CATALOG'),'exact catalog required')
class CoverageTest(unittest.TestCase):
    catalog=Path(os.environ.get('ORIGINS_ART_CATALOG','/nonexistent-exact-catalog'))

    def test_all_signed_labels(self):
        v=audit(self.catalog)
        self.assertEqual(v['signedUniqueLabels'],136)
        self.assertEqual(v['candidateSourceLabels'],136)
        self.assertEqual(v['signedFamilyCount'],77)
        self.assertEqual(v['categoryCounts'],{'common_shared':18,'common_specific':41,'rare_signature':77})
        self.assertEqual(v['retainedPriorSourceCount'],9)
        self.assertEqual(v['newCandidateSourceCount'],127)
        self.assertEqual(v['missing'],[])
        self.assertTrue(all(not x['mountAuthorized'] and not x['nativeClientObserved'] for x in v['items']))

    def invalid_manual(self,mutation,message):
        with tempfile.TemporaryDirectory() as d:
            v=json.loads((HERE/'manual.json').read_text())
            mutation(v)
            p=Path(d)/'manual.json';p.write_text(json.dumps(v))
            with self.assertRaisesRegex(ValueError,message): audit(self.catalog,manual=p)

    def test_missing_candidate(self):
        self.invalid_manual(lambda v:v['studies'].pop(),'missing exact signed visual source')

    def test_duplicate_identity_unique_study(self):
        def tamper(v):
            r=deepcopy(v['studies'][0]);r['study']+='-duplicate';v['studies'].append(r)
        self.invalid_manual(tamper,'duplicate signed material identity')

    def test_family_mismatch(self):
        self.invalid_manual(lambda v:v['studies'][0]['manual'].update(family='F090'),'wrong source family')

    def test_tampered_pixels(self):
        self.invalid_manual(lambda v:v['studies'][0]['proof']['after'].update(sha256='0'*64),'manual shape proof changed')

    def test_unsigned_alias(self):
        self.invalid_manual(lambda v:v['studies'][0]['manual'].update(name='Unapproved New Wax'),'wrong source family')


if __name__=='__main__':
    unittest.main()
