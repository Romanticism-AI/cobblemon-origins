import os
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from review_variants import review
SOURCE=Path(__file__).parent/'manual.json'
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source required')
class VariantTest(unittest.TestCase):
    def test_exact_alternatives(self):
        items,proof=review(SOURCE,Path(os.environ['ORIGINS_ART_CATALOG']))
        self.assertEqual((25,136,34),(len(items),proof['baselineCoverageRetained'],proof['baselineHoldsRetained']))
        self.assertFalse(proof['mountAuthorized'])
    def test_tamper(self):
        for mutate in (
            lambda v:v['studies'][0]['manual'].update(family='F090'),
            lambda v:v['studies'][0]['manual'].update(category='common_shared'),
            lambda v:v['studies'].pop(),
            lambda v:v.update(unbound=False),
            lambda v:v['studies'][0]['proof']['after'].update(sha256='0'*64),
        ):
            with self.subTest(mutate=mutate),TemporaryDirectory() as t:
                p=Path(t)/'manual.json';v=json.loads(SOURCE.read_text());mutate(v);p.write_text(json.dumps(v))
                with self.assertRaises(ValueError):review(p,Path(os.environ['ORIGINS_ART_CATALOG']))
if __name__=='__main__':unittest.main()
