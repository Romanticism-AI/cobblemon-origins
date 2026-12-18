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
from lullaby_microphone import CMD,KEY,NS,REF,PARTS,approval,data,dispatch,export

CATALOG=Path(os.environ['ORIGINS_STAGE_II']) if 'ORIGINS_STAGE_II' in os.environ else None


class LullabyTests(unittest.TestCase):
    def test_swept_yoke_is_open_and_native_uv_matches_editor(self):
        bb,assets=data()
        prefix='assets/'+NS
        held=assets[f'{prefix}/models/item/{KEY}.json']
        self.assertEqual(bb['display'],held['display'])
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',')[1]),
                         assets[f'{prefix}/textures/item/{KEY}.png'])
        self.assertEqual(len(bb['elements']),25)
        self.assertEqual({e['uuid'] for e in bb['elements']},
                         {u for g in bb['outliner'] for u in g['children']})
        for a,b in zip(bb['elements'],held['elements']):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            for f in a['faces']:
                self.assertEqual([v/4 for v in a['faces'][f]['uv']],b['faces'][f]['uv'])
        for p in [(5.21,13,8),(10.81,13,8)]:
            self.assertFalse(any(all(a<=u<=b for a,u,b in zip(lo,p,hi)) for _,_,_,lo,hi in PARTS))
        for (n,_,_,a,b),(m,_,_,c,d) in combinations(PARTS,2):
            if all(min(w,x)>max(y,z) for w,x,y,z in zip(b,d,a,c)):
                self.assertFalse(any(u==v for s,t in ((a,c),(b,d)) for u,v in zip(s,t)), (n,m))

    def test_small_icon_high_contrast_and_alpha(self):
        _,files=data()
        im=Image.open(BytesIO(files[f'assets/{NS}/textures/item/{KEY}_icon.png']))
        self.assertEqual((im.mode,im.size),('RGBA',(32,32)))
        a=im.getchannel('A')
        self.assertEqual(a.getextrema(),(0,255))
        self.assertGreater(sum(1 for p in a.tobytes() if p),220)
        self.assertGreaterEqual(sum(1 for r,g,b,a in zip(*[iter(im.tobytes())]*4) if a and r>190 and g>166),20)

    def test_preview_switch_is_exact_and_falls_back(self):
        root,base=dispatch()
        def effective(n):
            matches=[r['model'] for r in root['overrides'] if n>=r['predicate']['custom_model_data']]
            return matches[-1] if matches else None
        self.assertEqual([effective(n) for n in (0,423211,CMD-1,CMD,CMD+1,2_000_000)],
                         [None,None,None,REF,NS+':item/preview_vanilla_stick',NS+':item/preview_vanilla_stick'])
        self.assertEqual({k:v for k,v in root.items() if k!='overrides'},base)

    @unittest.skipUnless(CATALOG,'Set ORIGINS_STAGE_II to the exact approval input')
    def test_pack_determinism_and_approval_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            a,b,c,e=[p/x for x in ('a.zip','b.zip','c.zip','e.zip')]
            export(CATALOG,a,b)
            export(CATALOG,c,e)
            self.assertEqual(a.read_bytes(),c.read_bytes())
            self.assertEqual(b.read_bytes(),e.read_bytes())
            with ZipFile(a) as editor,ZipFile(b) as preview:
                self.assertNotIn('pack.mcmeta',editor.namelist())
                self.assertFalse(any(name.startswith(('data/','assets/minecraft/')) for name in editor.namelist()))
                self.assertEqual(json.loads(preview.read('pack.mcmeta'))['pack']['pack_format'],34)
                self.assertFalse(any(name.startswith('data/') for name in preview.namelist()))
                prefix='assets/'+NS
                for n in preview.namelist():
                    if n.startswith(prefix+'/models') and n.endswith('.json'):
                        model=json.loads(preview.read(n))
                        for reference in model['textures'].values():
                            ns,key=reference.split(':')
                            if ns!='minecraft':
                                self.assertIn(f'assets/{ns}/textures/{key}.png',preview.namelist())
                for name in editor.namelist():
                    if name.startswith('assets/'):
                        self.assertEqual(editor.read(name),preview.read(name))
            spoof=p/'spoof'
            spoof.write_bytes(CATALOG.read_bytes()+b'\n')
            with self.assertRaises(ValueError):
                approval(spoof)


if __name__=='__main__':
    unittest.main()
