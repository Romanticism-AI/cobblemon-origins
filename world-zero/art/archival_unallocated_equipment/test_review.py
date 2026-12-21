import base64,json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from export_review import build,export,png
HERE=Path(__file__).parent
class ReviewTests(unittest.TestCase):
    def test_unallocated_art_geometry(self):
        for r in json.loads((HERE/'source.json').read_text())['studies']:
            model,bb,texture,icon,proof=build(r)
            self.assertIsNone(proof['slot'])
            self.assertEqual(bb['name'],r['name'])
            self.assertEqual(set(model['display']),{'gui','fixed','ground'})
            self.assertEqual(model['display'],bb['display'])
            self.assertEqual(base64.b64decode(bb['textures'][0]['source'].split(',')[1]),png(texture))
            for a,b in zip(model['elements'],bb['elements'],strict=True):
                self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
                if 'rotation' in a:self.assertEqual(b['rotation'],[0,0,a['rotation']['angle']])
                for side in a['faces']:self.assertEqual(a['faces'][side]['uv'],[v/4 for v in b['faces'][side]['uv']])
    def test_reject_authority_and_pixels(self):
        for k,val in (('slot','weapon'),('nameStatus','named_in_v022'),('name','Balloon Decoy')):
            row=json.loads((HERE/'source.json').read_text())['studies'][0];row[k]=val
            with self.assertRaises(ValueError):build(row)
        row=json.loads((HERE/'source.json').read_text())['studies'][0];row['art']['sha256']='0'*64
        with self.assertRaises(ValueError):build(row)
    @unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
    def test_catalog_registry_and_exports(self):
        with TemporaryDirectory() as t:
            out=Path(t)/'review';export(HERE/'source.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
            p=json.loads((out/'Proof.json').read_text())
            self.assertEqual(0,p['signedResolvedSlotCountChanges'])
            self.assertEqual(3,len(p['items']))
            self.assertFalse(p['mountAuthorized'])
            self.assertTrue(all(x['slot'] is None for x in p['items']))
            self.assertEqual(len(list(out.glob('*.bbmodel'))),3)
            self.assertEqual(sum(x['cuboids'] for x in p['items']),51)
            self.assertFalse(list(out.rglob('pack.mcmeta')))
if __name__=='__main__':unittest.main()
