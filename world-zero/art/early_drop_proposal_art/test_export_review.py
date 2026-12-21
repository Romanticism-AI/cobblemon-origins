import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from render_proposal import audit,export

HERE=Path(__file__).parent
CATALOG=os.environ.get('ORIGINS_ART_CATALOG')
@unittest.skipUnless(CATALOG,'exact Stage II source not supplied')
class EarlyArtTest(unittest.TestCase):
    def setUp(self):
        self.catalog=Path(CATALOG)
        self.source=HERE/'manual.json'
    def test_exact_outputs(self):
        with TemporaryDirectory() as t:
            out=Path(t)/'review';export(self.source,self.catalog,out)
            p=json.loads((out/'Proof.json').read_text())
            self.assertEqual(11,len(list(out.glob('*.png'))))
            self.assertEqual(7,p['heldAmbiguityCount'])
            self.assertEqual(0,p['signedDropCoverageChanges'])
            self.assertFalse(p['mountAuthorized'])
    def test_scope_and_tampering(self):
        for mutate in (
            lambda v:v.update(proposalOnly=False),
            lambda v:v['studies'].pop(),
            lambda v:v['studies'].append(v['studies'][0]),
            lambda v:v['studies'][0]['manual'].update(nameBasis='approved name'),
            lambda v:v['studies'][0]['manual'].update(category='rare_signature'),
            lambda v:v['studies'][0]['proof']['after'].update(sha256='0'*64),
        ):
            with self.subTest(mutate=mutate),TemporaryDirectory() as t:
                p=Path(t)/'source.json';v=json.loads(self.source.read_text())
                mutate(v);p.write_text(json.dumps(v))
                with self.assertRaises(ValueError):audit(p,self.catalog)

if __name__=='__main__':unittest.main()
