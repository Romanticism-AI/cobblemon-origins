from io import BytesIO
import json,os
from pathlib import Path
from zipfile import ZipFile
import unittest
from PIL import Image
from signature_drop_resource_review import build,selected,VANILLA,KEYS,FALLBACK

class SignatureDropArt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=os.environ.get('ORIGINS_DROP_REGISTRY_REPORT')
        if not p:raise unittest.SkipTest('Exact registry report needed')
        cls.raw=Path(p).read_bytes()
    def test_six_exact_model_slots_others_preserve_stock(self):
        raw=build(self.raw);self.assertEqual(raw,build(self.raw))
        with ZipFile(BytesIO(raw)) as z:
            main=json.loads(z.read(VANILLA));overrides=main['overrides']
            self.assertEqual(len(overrides),12)
            self.assertIsNone(selected(overrides,0))
            rows=json.loads(self.raw)['descriptors']
            proof=json.loads(z.read('origins-signature-drop-review.json'))
            chosen=set(KEYS.values())
            self.assertEqual({r['identity'] for r in proof['icons']},chosen)
            for r in rows:
                n=r['modelId']
                result=selected(overrides,n)
                if r['identity'] in chosen:
                    self.assertEqual(result,r['prospectiveArtPath'])
                    self.assertEqual(selected(overrides,n+1),FALLBACK)
                    stem=result.split(':item/',1)[1]
                    with Image.open(BytesIO(z.read('assets/origins_drop/textures/item/'+stem+'.png'))) as im:self.assertEqual(im.size,(32,32))
                else:self.assertIn(result,(None,FALLBACK))
            self.assertTrue(all(not k.startswith('data/') for k in z.namelist()))
            self.assertFalse(proof['productionMounted'] or proof['nativeIssuance'])
    def test_stale_registry_refused(self):
        with self.assertRaises(ValueError):build(self.raw+b'\n')
if __name__=='__main__':unittest.main()
