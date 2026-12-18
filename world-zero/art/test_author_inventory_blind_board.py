from io import BytesIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from author_inventory_blind_board import export, render_slots
from export_native_pixel_studio import build


class InventoryBlindBoards(unittest.TestCase):
    def test_exact_pixels_at_both_backgrounds_without_stretching(self):
        slot=Image.new('RGBA',(18,18),'#8b8b8b')
        imgs={key:Image.new('RGBA',(16,16)) for key in ('one','two')}
        for i,im in enumerate(imgs.values()):
            im.putpixel((2,4), (200+i*10,40,60,255))
        raw,key=render_slots(imgs,slot,15)
        self.assertEqual((raw,key),render_slots(imgs,slot,15))
        with Image.open(BytesIO(raw)) as board:
            for i,name in key.items():
                x=9+64*(i-1)
                expected=imgs[name].getpixel((2,4))[:3]
                self.assertEqual(board.getpixel((x+3,43)),expected)
                self.assertEqual(board.getpixel((x+24,43)),expected)
                self.assertEqual(board.getpixel((x+2,43)),(139,139,139))
                self.assertEqual(board.getpixel((x+23,43)),(52,50,61))

    def test_reject_scaled_sprite(self):
        slot=Image.new('RGBA',(18,18))
        with self.assertRaisesRegex(ValueError,'native sprites'):
            render_slots({'wide':Image.new('RGBA',(17,16)),'narrow':Image.new('RGBA',(16,16))},slot,15)

    @unittest.skipUnless(os.environ.get('ORIGINS_ART_OFFICIAL_TEXTURES'),'exact Java texture reference not supplied')
    def test_exact_reference_and_separate_unlabeled_board_and_key(self):
        with TemporaryDirectory() as work:
            root=Path(work)
            bundle=root/'study.zip'
            out=root/'output'
            ref=Path(os.environ['ORIGINS_ART_OFFICIAL_TEXTURES'])
            build(bundle)
            export(bundle,ref,out,['trail_cake','squirtle_hull'],17)
            self.assertEqual({p.name for p in out.iterdir()},{'Blind-First-Read.png','Private-First-Read-Key.json'})
            key=json.loads((out/'Private-First-Read-Key.json').read_text())
            self.assertEqual(set(key['key'].values()),{'trail_cake','squirtle_hull'})
            self.assertIs(key['clientRendered'],False)


if __name__=='__main__':
    unittest.main()
