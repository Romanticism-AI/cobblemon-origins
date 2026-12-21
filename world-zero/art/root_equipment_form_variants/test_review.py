import base64,json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_review import build,export,png,EXPECTED
HERE=Path(__file__).parent
class FormTests(unittest.TestCase):
    def test_exact_canonical_title_and_geometry(self):
        for r in json.loads((HERE/'source.json').read_text())['studies']:
            m,b,t,i,p=build(r)
            self.assertEqual(b['name'],r['name'])
            self.assertEqual(p['slot'],EXPECTED[r['family']][4])
            self.assertEqual(m['display'],b['display'])
            self.assertEqual(base64.b64decode(b['textures'][0]['source'].split(',')[1]),png(t))
            for a,c in zip(m['elements'],b['elements'],strict=True):
                self.assertEqual((a['from'],a['to']),(c['from'],c['to']))
                if 'rotation' in a:self.assertEqual(c['rotation'],[0,0,a['rotation']['angle']])
                for f in a['faces']:self.assertEqual(a['faces'][f]['uv'],[v/4 for v in c['faces'][f]['uv']])
    def test_tamper(self):
        for k,val in (('slot','weapon'),('nameStatus','named_in_v022'),('name','Bedrock Bulwark')):
            r=json.loads((HERE/'source.json').read_text())['studies'][0];r[k]=val
            with self.assertRaises(ValueError):build(r)
        r=json.loads((HERE/'source.json').read_text())['studies'][0];r['art']['sha256']='0'*64
        with self.assertRaises(ValueError):build(r)
    @unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
    def test_catalog_and_export(self):
        with TemporaryDirectory() as t:
            out=Path(t)/'review';export(HERE/'source.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
            p=json.loads((out/'Proof.json').read_text())
            self.assertFalse(p['mountAuthorized'])
            self.assertFalse(p['previousPreviewReplaced'])
            self.assertEqual(sum(x['cuboids'] for x in p['items']),46)
            self.assertEqual(len(list(out.glob('*.bbmodel'))),3)
            self.assertFalse(list(out.rglob('pack.mcmeta')))
if __name__=='__main__':unittest.main()
