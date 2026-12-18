from base64 import b64decode
from io import BytesIO
from itertools import combinations
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image
from topknot_pendant import FACES,KEY,NAME,NS,PARTS,REF,data,export

CATALOG=os.environ.get('ORIGINS_STAGE_II')


class TopknotTests(unittest.TestCase):
    def test_exact_native_namespaced_aliases_and_embedded_editor_atlas(self):
        rows=data(); root='assets/'+NS
        bb=rows[KEY+'.bbmodel']; java=rows[root+'/models/item/'+KEY+'.json']
        sprite=rows[root+'/models/item/'+KEY+'_icon.json']
        self.assertEqual(set(rows),{KEY+'.bbmodel',root+'/models/item/'+KEY+'.json',
                        root+'/models/item/'+KEY+'_icon.json',root+'/textures/item/'+KEY+'.png',
                        root+'/textures/item/'+KEY+'_icon.png'})
        self.assertEqual((bb['name'],bb['meta']['model_format']),(NAME,'java_block'))
        self.assertEqual(java['textures'],{'0':REF,'particle':REF})
        self.assertEqual(sprite['textures'],{'layer0':REF+'_icon'})
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',')[1]),
                         rows[root+'/textures/item/'+KEY+'.png'])
        self.assertEqual(bb['display'],java['display'])
        self.assertEqual(len(bb['elements']),28)
        self.assertEqual({e['uuid'] for e in bb['elements']},
                         {u for out in bb['outliner'] for u in out['children']})
        for edit,native in zip(bb['elements'],java['elements']):
            self.assertEqual((edit['from'],edit['to']),(native['from'],native['to']))
            for f in FACES:
                self.assertEqual([v/4 for v in edit['faces'][f]['uv']],native['faces'][f]['uv'])
                self.assertEqual(native['faces'][f]['texture'],'#0')
            self.assertTrue(all(-16<=a<b<=32 for a,b in zip(edit['from'],edit['to'])))

    def test_open_chain_and_connected_setting(self):
        for x,y in ((6.0,14.4),(8.0,13.0),(10.0,12.1),(8.3,15.5)):
            self.assertFalse(any(a[0]<=x<=b[0] and a[1]<=y<=b[1] for _,_,_,a,b in PARTS))
        for (n,_,_,a,b),(m,_,_,c,d) in combinations(PARTS,2):
            if all(min(x,y)>max(z,t) for x,y,z,t in zip(b,d,a,c)):
                self.assertFalse(any(x==y for lo,hi in ((a,c),(b,d)) for x,y in zip(lo,hi)), (n,m))
        reached={0}
        old=-1
        while len(reached)!=old:
            old=len(reached)
            for i,(_,_,_,a,b) in enumerate(PARTS):
                if i not in reached and any(
                        all(min(x,y)>max(z,t) for x,y,z,t in zip(b,PARTS[j][4],a,PARTS[j][3]))
                        for j in reached):
                    reached.add(i)
        self.assertEqual(len(reached),len(PARTS))

    def test_native_32_pixel_sprite_has_clear_center(self):
        im=Image.open(BytesIO(data()['assets/'+NS+'/textures/item/'+KEY+'_icon.png']))
        self.assertEqual((im.size,im.mode),((32,32),'RGBA'))
        self.assertEqual(im.getpixel((16,8))[3],0)
        self.assertGreater(sum(a==255 for a in im.getchannel('A').tobytes()),200)

    @unittest.skipUnless(CATALOG,'Provide exact Stage II file via ORIGINS_STAGE_II')
    def test_package_is_deterministic_and_has_no_cmd_or_mount(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);one=p/'one.zip';two=p/'two.zip'
            receipt=export(Path(CATALOG),one)
            export(Path(CATALOG),two)
            self.assertEqual(one.read_bytes(),two.read_bytes())
            self.assertIsNone(receipt['cmd'])
            self.assertFalse(receipt['production_mount'])
            with ZipFile(one) as z:
                self.assertEqual(json.loads(z.read('Art-Candidate-Proof.json')),receipt)
                self.assertFalse(any(x.startswith(('assets/minecraft/','data/')) or x=='pack.mcmeta'
                                     for x in z.namelist()))
                self.assertTrue(all(b'custom_model_data' not in z.read(x)
                                    for x in z.namelist() if x.endswith('.json')))


if __name__=='__main__':
    unittest.main()
