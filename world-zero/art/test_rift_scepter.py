from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from PIL import Image
from rift_scepter import build,export,FACES,PARTS,NS,ID


class RiftScepterArtTest(unittest.TestCase):
    def test_editable_and_minecraft_views_share_geometry_and_face_uv(self):
        atlas,_,bb,model,sprite=build()
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',',1)[1]),atlas)
        self.assertEqual(len(bb['elements']),len(model['elements']))
        all_uids={part['uuid'] for part in bb['elements']}
        self.assertEqual(len(all_uids),len(model['elements']))
        self.assertEqual(all_uids,{u for group in bb['outliner'] for u in group['children']})
        for a,b in zip(bb['elements'],model['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertTrue(all(-16<=x<y<=32 for x,y in zip(a['from'],a['to'])))
            self.assertEqual(set(a['faces']),set(FACES))
            for face in FACES:
                self.assertEqual([p/4 for p in a['faces'][face]['uv']],b['faces'][face]['uv'])
                self.assertTrue(all(0<=p<=16 for p in b['faces'][face]['uv']))
                self.assertEqual(b['faces'][face]['texture'],'#0')
        self.assertEqual(bb['display'],model['display'])
        self.assertEqual(sprite['textures']['layer0'],f'{NS}:item/{ID}_icon')

    def test_suspended_prism_has_real_open_clearance(self):
        def overlap(a,b):
            return all(max(x,u)<min(y,v) for x,y,u,v in zip(a[3],a[4],b[3],b[4]))
        shards=[p for p in PARTS if p[1]=='Suspended prism']
        mounts=[p for p in PARTS if p[1]=='Split aperture']
        self.assertGreaterEqual(len(shards),4)
        self.assertTrue(all(not overlap(a,b) for a in shards for b in mounts))
        front=[p for p in mounts if p[0]=='North jaw riser'][0]
        rear=[p for p in mounts if p[0]=='Set-back riser'][0]
        self.assertGreater(rear[3][2]-front[3][2],1)

    def test_hand_painted_sprite_stays_readable_on_transparent_background(self):
        _,sprite,_,_,_=build()
        with Image.open(BytesIO(sprite)) as im:
            self.assertEqual((im.mode,im.size),('RGBA',(32,32)))
            raw=im.tobytes()
            pixels=[raw[k:k+4] for k in range(0,len(raw),4)]
            coverage=sum(p[3]>0 for p in pixels)
            self.assertTrue(100<coverage<380)
            self.assertGreater(len({p for p in pixels if p[3]}),12)
            self.assertTrue(all(p[3] in (0,255) for p in pixels))
            self.assertEqual(im.getpixel((0,0))[3],0)

    def test_rejects_unreviewed_item_and_never_exports_install_hooks(self):
        data={'registry':[{'id':'F007','species':'Abra','class':'Mage','approval':'user_approved'}],
              'approvedNotes':['F007: Rift Scepter / Spatial Anchor']}
        with TemporaryDirectory() as tmp:
            t=Path(tmp)
            source=t/'catalog.json'
            source.write_text(json.dumps(data))
            z=t/'candidate.zip'
            export(source,z)
            with ZipFile(z) as a:
                self.assertEqual(len(a.namelist()),7)
                self.assertTrue(all('pack.mcmeta' not in f and not f.startswith('data/') for f in a.namelist()))
                model=json.loads(a.read(f'assets/{NS}/models/item/{ID}.json'))
                self.assertNotIn('overrides',model)
                proof=json.loads(a.read('Art-Candidate-Proof.json'))
                self.assertFalse(any(proof[n] for n in ('item_issued','gameplay_effect','native_held_pose_reviewed')))
            data['approvedNotes']=[]
            source.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'reviewed'):
                export(source,t/'bad.zip')
