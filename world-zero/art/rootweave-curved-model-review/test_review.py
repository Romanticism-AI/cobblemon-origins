from base64 import b64decode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
import model

class Review(unittest.TestCase):
    def spec(self):return json.loads((model.HERE/'geometry.json').read_text())
    def test_solid_connected_and_native_parity(self):
        doc=self.spec();bb,game,t=model.build(doc)
        self.assertEqual(len(model.validate(doc['parts'])),32)
        self.assertEqual(len(bb['elements']),32)
        self.assertEqual(len(game['elements']),32)
        self.assertEqual(bb['display'],game['display'])
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',',1)[1]),t)
        for a,b in zip(bb['elements'],game['elements']):
            self.assertEqual(a['from'],b['from']);self.assertEqual(a['to'],b['to'])
            self.assertEqual(a['origin'],b['rotation']['origin'])
            self.assertEqual(a['rotation'][2],b['rotation']['angle'])
            for face,uv in a['faces'].items():
                self.assertEqual([v/4 for v in uv['uv']],b['faces'][face]['uv'])
        self.assertEqual(game['display']['firstperson_righthand']['rotation'][1],-game['display']['firstperson_lefthand']['rotation'][1])
        self.assertEqual(game['display']['thirdperson_righthand']['rotation'][2],-game['display']['thirdperson_lefthand']['rotation'][2])
    def test_negative_geometry_refusals(self):
        bad=self.spec();bad['parts'][0][-1]=30
        with self.assertRaisesRegex(ValueError,'invalid cuboid'):model.build(bad)
        bad=self.spec();bad['parts'][0][3][0]=15.95
        with self.assertRaisesRegex(ValueError,'invalid cuboid'):model.build(bad)
        bad=self.spec();bad['parts'][-1][3]=[14,2,5]
        with self.assertRaisesRegex(ValueError,'disconnected'):model.build(bad)
        bad=self.spec();bad['parts'][22][3][2]=7.54 # original coincident front on cutting heel
        with self.assertRaisesRegex(ValueError,'coplanar'):model.build(bad)
    def test_deterministic_and_exact_id(self):
        with TemporaryDirectory() as t:
            a=Path(t)/'a';b=Path(t)/'b'
            r=model.render(a);model.render(b)
            self.assertTrue(r['reviewOnly']);self.assertFalse(r['mounted'])
            self.assertEqual(r['identity']['cmd'],423274)
            for p in a.iterdir():self.assertEqual(p.read_bytes(),(b/p.name).read_bytes())
            self.assertEqual(sha256((a/'rootweave_curved.json').read_bytes()).hexdigest(),
                '580b56024fccba967841509b2bbe8e80817d73de80bdb4d9f69bd7b84f58da48')

if __name__=='__main__':unittest.main()
