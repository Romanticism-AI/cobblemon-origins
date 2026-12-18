from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from starter_tool_sprites import IDS, art16, art32, export_review
from test_inventory_material_sprites import create, build


class StarterToolSprites(TestCase):
    def test_three_primary_silhouettes_and_native_alpha(self):
        bounds=[]
        for k in IDS:
            small,big=art16(k),art32(k)
            self.assertEqual(small.size,(16,16))
            self.assertEqual(big.size,(32,32))
            self.assertTrue(set(big.getchannel('A').tobytes())=={0,255})
            self.assertTrue(set(small.getchannel('A').tobytes())=={0,255})
            self.assertTrue(all(1<=u<=15 for u in small.getbbox()))
            bounds.append(sha256(small.getchannel('A').tobytes()).hexdigest())
        self.assertEqual(len(set(bounds)),3)
        shears=art16('stormkeeper_shears')
        self.assertEqual(shears.getpixel((3,12))[3],0)
        self.assertEqual(shears.getpixel((8,12))[3],0)
        self.assertEqual(shears.getpixel((12,5))[3],0)

    def test_only_sprite_pair_and_manifest_no_mount(self):
        with TemporaryDirectory() as temp:
            p=Path(temp)
            create(p/'starter')
            build(p/'regional',p/'starter/ORIGINS-Stillwing-Starter-Pack.zip')
            low=p/'regional/ORIGINS-Regional-Professions-Combined.zip'
            out=p/'sprites.zip'
            export_review(out,[low])
            with ZipFile(out) as z:
                self.assertEqual(set(z.namelist()),{'ORIGINS-Tool-Sprite-Proof.json',
                    *[f'{stem}/{key}.png' for stem in ('Sprites32','Silhouettes16') for key in IDS]})
