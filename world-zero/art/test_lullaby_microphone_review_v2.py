from collections import deque
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
import json,os,unittest
from PIL import Image
import lullaby_microphone_review_v2 as art

class LullabyV2(unittest.TestCase):
    def test_hand_placed_pixel_mask_and_readability_envelope(self):
        im=art.icon();self.assertEqual(im.size,(32,32));self.assertEqual(im.getbbox(),(9,2,30,31))
        self.assertEqual(sha256(im.tobytes()).hexdigest(),art.ICON_SHA)
        opaque={(x,y) for y in range(32) for x in range(32) if im.getpixel((x,y))[3]}
        self.assertEqual(len(opaque),290)
        done={next(iter(opaque))};q=deque(done)
        while q:
            x,y=q.popleft()
            for a in (-1,0,1):
                for b in (-1,0,1):
                    p=(x+a,y+b)
                    if p in opaque and p not in done:done.add(p);q.append(p)
        self.assertEqual(done,opaque)
    def test_editable_connected_geometry_and_uvs_without_selector(self):
        assets=art.data();bb=assets[art.KEY+'.bbmodel']
        self.assertEqual(len(bb['elements']),31)
        self.assertTrue(all(0<=a<b<=16 for p in art.PARTS for a,b in zip(p[3],p[4])))
        seen={0};q=deque(seen)
        while q:
            i=q.popleft();a=art.PARTS[i]
            for j,b in enumerate(art.PARTS):
                if j not in seen and all(max(lo,lo2)<min(hi,hi2) for lo,hi,lo2,hi2 in zip(a[3],a[4],b[3],b[4])):
                    seen.add(j);q.append(j)
        self.assertEqual(len(seen),len(art.PARTS))
        self.assertTrue(all(not k.startswith('assets/minecraft/') and k!='pack.mcmeta' for k in assets))
        model=assets[f'assets/{art.NS}/models/item/{art.KEY}.json']
        self.assertEqual(len(model['elements']),31)
        self.assertTrue(all(0<=v<=16 for e in model['elements'] for f in e['faces'].values() for v in f['uv']))
        self.assertEqual(art.atlas().size,(64,64))
    def test_exact_catalog_review_archive(self):
        c=os.getenv('ORIGINS_ART_CATALOG')
        if not c:self.skipTest('Exact Stage II catalog required')
        with TemporaryDirectory() as td:
            p=Path(td)/'review.zip';result=art.build(Path(c),p)
            self.assertEqual(result['archiveSha256'],'100bb91ec3a4a03a986ea0c57af26fcc438d8252f167146d6727763a06760ba0')
            self.assertFalse(result['selectorChanged'] or result['production_mount'])
            with ZipFile(p) as z:
                self.assertNotIn('pack.mcmeta',z.namelist())
                self.assertEqual(json.loads(z.read('Art-Candidate-Proof.json'))['rawIconSha256'],art.ICON_SHA)

if __name__=='__main__':unittest.main()
