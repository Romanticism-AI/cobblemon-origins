from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from inventory_material_sprites import MATERIALS, export, sprite, verify_underlays

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'articuno'),str(ROOT/'regional')]
from build_starter_art import create
from build_regional_art import build


class HarvestArt(TestCase):
    def test_native_alpha_scale_and_distinct_material_forms(self):
        masks=[]
        for key,item in MATERIALS.items():
            a=sprite(key,16);b=sprite(key,32)
            self.assertEqual((a.mode,a.size,b.mode,b.size),('RGBA',(16,16),'RGBA',(32,32)))
            self.assertEqual(a.getchannel("A").resize((32,32),Image.Resampling.NEAREST).tobytes(),
                             b.getchannel("A").tobytes())
            self.assertTrue(all(1<=u<=15 for u in a.getbbox()))
            self.assertTrue(set(a.getchannel("A").tobytes())=={0,255})
            mask={(x,y) for y in range(16) for x in range(16) if a.getpixel((x,y))[3]}
            self.assertGreaterEqual(len(mask),94)
            self.assertLessEqual(len(mask),134)
            todo=[next(iter(mask))]
            seen=set(todo)
            while todo:
                x,y=todo.pop()
                around={(x+dx,y+dy) for dx in (-1,0,1) for dy in (-1,0,1)}
                for p in (around&mask)-seen:
                    seen.add(p);todo.append(p)
            self.assertEqual(seen,mask,key)
            self.assertLessEqual(len(set(a.tobytes()[i:i+4] for i in range(0,1024,4))),len(item.palette)+1)
            masks.append(mask)
        for left,right in combinations(masks,2):
            self.assertLess(len(left&right)/len(left|right),.8)

    def test_exact_underlay_aliases_optional_pack_and_foreign_owner_refusal(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            create(p/'stillwing')
            build(p/'regional',p/'stillwing/ORIGINS-Stillwing-Starter-Pack.zip')
            under=p/'regional/ORIGINS-Regional-Professions-Combined.zip'
            out=p/'sprites.zip'
            export(out,[under])
            with ZipFile(out) as z:
                unexpected=[n for n in z.namelist() if n.startswith(('assets/minecraft/','data/'))]
                self.assertEqual(unexpected,[])
                self.assertEqual(json.loads(z.read('pack.mcmeta'))['pack']['pack_format'],34)
                for key,s in MATERIALS.items():
                    ref=json.loads(z.read(f'assets/{s.namespace}/models/item/{key}.json'))
                    self.assertEqual(ref['textures']['layer0'],f'{s.namespace}:item/{key}')
                    raw=z.read(f'assets/{s.namespace}/textures/item/{key}.png')
                    self.assertEqual(Image.open(BytesIO(raw)).tobytes(),sprite(key).tobytes())
            again=p/'again.zip';export(again,[under]);self.assertEqual(out.read_bytes(),again.read_bytes())
            bad=p/'bad.zip'
            with ZipFile(bad,'w') as z:
                z.writestr('assets/minecraft/models/item/stick.json',json.dumps({'overrides':[
                    {'predicate':{'custom_model_data':423211},'model':'foreign:item/unknown'},
                    {'predicate':{'custom_model_data':423212},'model':'minecraft:item/stick'},
                ]}))
            with self.assertRaisesRegex(ValueError,'does not isolate'):
                verify_underlays([under,bad])
            with self.assertRaisesRegex(ValueError,'current resource-pack stack'):
                verify_underlays([])
