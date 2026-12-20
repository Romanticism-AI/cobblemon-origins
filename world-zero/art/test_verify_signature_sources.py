import copy,json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from verify_signature_sources import ROOT,verify

class SourceAuditTest(unittest.TestCase):
    def setUp(self):
        self.catalog=Path(os.environ['ORIGINS_ART_CATALOG'])
        self.manifest=json.loads((ROOT/'world-zero/art/signature_source_candidates.json').read_text())
    def check_bad(self,change):
        v=copy.deepcopy(self.manifest);change(v)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json';p.write_text(json.dumps(v));
            with self.assertRaises(ValueError):verify(self.catalog,p)
    def test_exact_and_mutations(self):
        a=verify(self.catalog);self.assertEqual(a['candidateRows'],103);self.assertEqual(len(a['unmatched']),3)
        for f in (
            lambda v:v.update(nativeClientApprovedCountClaimed=1),
            lambda v:v['families'][0]['pieces'][0].update(nativeClientApproved=True),
            lambda v:v['families'][0]['pieces'][0].update(runtimeBindingVerified=True),
            lambda v:v['families'][0]['pieces'][0].update(slot='relic'),
            lambda v:v['families'][0]['pieces'][0]['sourceCandidates'][0].update(sourceSha256='0'*64),
            lambda v:v['families'][0]['pieces'][0]['sourceCandidates'][0].update(path='world-zero/art/../../README.md'),
            lambda v:v['families'][0]['pieces'].pop(),
            lambda v:v['families'][1]['pieces'][1]['sourceCandidates'].append(v['families'][0]['pieces'][0]['sourceCandidates'][0]),
            lambda v:v.update(piecesWithSourceCandidates=106),
        ):self.check_bad(f)

if __name__=='__main__':unittest.main()
