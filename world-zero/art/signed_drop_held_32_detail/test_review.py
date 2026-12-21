import os,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import export
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II source required')
class DetailReview(unittest.TestCase):
 def test_only_meaningful_detail_candidates(self):
    with TemporaryDirectory() as t:
        out=Path(t)/'review';export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
        p=json.loads((out/'Proof.json').read_text())
        self.assertEqual(len(p['items']),3);self.assertEqual(len(p['rejectedWithoutNewSource']),3)
        self.assertTrue(all(x['nativeGrid']==[32,32] and x['visualHold'] and not x['mountAuthorized'] for x in p['items']))
        self.assertFalse(p['prior16PreviewReplaced'])
 def test_tamper(self):
    with TemporaryDirectory() as t:
        path=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());v['studies'][0]['proof']['rgbaSHA256']='0'*64;path.write_text(json.dumps(v))
        with self.assertRaises(ValueError):export(path,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'out')
if __name__=='__main__':unittest.main()
