import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from stock_block_review import DIRECT, TOP, texture_for, verified_pngs


class StockBlockReviewTest(TestCase):
    def test_faces_and_out_of_scope_materials(self):
        self.assertEqual([texture_for('basalt',dy) for dy in (-1,0,1)],
                         ['basalt_top','basalt_side','basalt_top'])
        self.assertEqual(texture_for('moss_block',1),'moss_block')
        for args in (('../../outside',0),('air',1),('spruce_log',2),('spruce_log',True)):
            with self.assertRaises(ValueError):
                texture_for(*args)

    def test_wrong_jar_never_reads_a_texture(self):
        with TemporaryDirectory() as tmp:
            fake=Path(tmp)/'vanilla.jar'
            with ZipFile(fake,'w') as z:
                z.writestr('assets/minecraft/textures/block/tuff.png',b'fake')
            with self.assertRaisesRegex(ValueError,'official'):
                list(verified_pngs(fake,{'tuff'}))

    def test_exact_assets_and_column_face_models(self):
        jar=os.environ.get('ORIGINS_STOCK_CLIENT_1211')
        if not jar:
            self.skipTest('exact official 1.21.1 client asset archive not supplied')
        path=Path(jar)
        names=set(DIRECT)|{texture for pair in TOP.values() for texture in pair}
        self.assertEqual(set(dict(verified_pngs(path,names))),names)
        with ZipFile(path) as z:
            for kind,(side,top,bottom) in TOP.items():
                model=json.loads(z.read('assets/minecraft/models/block/'+kind+'.json'))
                self.assertEqual(model['parent'],'minecraft:block/cube_column')
                self.assertEqual(model['textures'],{'end':'minecraft:block/'+top,'side':'minecraft:block/'+side})
                self.assertEqual(top,bottom)
