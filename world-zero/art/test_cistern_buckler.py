from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image

from cistern_buckler import CMD, KEY, NS, REF, SIDES, data, export
from bind_private_cistern_buckler import FALLBACK, STOCK_BLOCK, binding


def choose(root,cmd,blocking):
    winning='stock'
    for override in root['overrides']:
        p=override['predicate']
        if cmd>=p.get('custom_model_data',0) and blocking>=p.get('blocking',0):
            winning=override['model']
    return winning


class CisternBucklerQA(TestCase):
    def test_native_and_editor_carry_the_same_29_blocks_and_pixels(self):
        bb,native=data()
        prefix='assets/'+NS
        m=native[prefix+'/models/item/'+KEY+'.json']
        self.assertEqual(len(bb['elements']),29)
        vis={idea['uuid'] for idea in bb['elements']}
        self.assertEqual(len(vis),29)
        self.assertEqual({uid for node in bb['outliner'] for uid in node['children']},vis)
        for a,b in zip(bb['elements'],m['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertTrue(all(0<=x<y<=16 for x,y in zip(a['from'],a['to'])))
            for f in SIDES:
                self.assertEqual(a['faces'][f]['uv'],[v*4 for v in b['faces'][f]['uv']])
        atlas=native[prefix+'/textures/item/'+KEY+'.png']
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',')[1]),atlas)
        self.assertEqual(Image.open(BytesIO(atlas)).size,(64,64))
        icon=Image.open(BytesIO(native[prefix+'/textures/item/'+KEY+'_icon.png']))
        self.assertEqual(icon.size,(32,32))
        self.assertEqual(icon.getpixel((0,0))[3],0)
        self.assertGreaterEqual(len(icon.getcolors(1024)),12)
        self.assertEqual(native[prefix+'/models/item/'+KEY+'_blocking.json']['parent'],REF)

    def test_deterministic_unbound_assets_do_not_replace_any_stock_model(self):
        with TemporaryDirectory() as folder:
            a,b=[Path(folder)/(name+'.zip') for name in ('a','b')]
            proof=export(a);export(b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertEqual(proof['candidateCmd'],423279)
            self.assertFalse(proof['gameplayMounted'])
            with ZipFile(a) as z:
                self.assertFalse(any(name.startswith('assets/minecraft/') for name in z.namelist()))
                doc=json.loads(z.read('Art-Candidate-Proof.json'))
                self.assertFalse(doc['clientRenderVerified'])

    def test_preview_releases_higher_and_lower_cmds_to_stock_in_both_shield_poses(self):
        stock={'parent':'builtin/entity','gui_light':'front',
               'overrides':[{'predicate':{'blocking':1},'model':'item/shield_blocking'}]}
        root,fallback=binding(stock)
        self.assertEqual(fallback,{'parent':'builtin/entity','gui_light':'front'})
        for other in (0,CMD-1):
            self.assertEqual((choose(root,other,0),choose(root,other,1)),('stock','item/shield_blocking'))
        self.assertEqual((choose(root,CMD,0),choose(root,CMD,1)),(REF,REF+'_blocking'))
        for other in (CMD+1,2147483647):
            self.assertEqual((choose(root,other,0),choose(root,other,1)),(FALLBACK,STOCK_BLOCK))
        with self.assertRaisesRegex(ValueError,'single blocking'):
            binding({**stock,'overrides':stock['overrides']+[{'predicate':{'custom_model_data':7}}]})
