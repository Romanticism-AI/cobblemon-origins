from pathlib import Path
import unittest
import tempfile
import os,json
from PIL import Image
from archived_warm_drops import DESIGN,art,build
class ArchiveWarm(unittest.TestCase):
    def test_16_shapes_alpha(self):
        ims=[art(k).resize((16,16),Image.Resampling.NEAREST) for k in DESIGN]
        masks=[x.getchannel('A').tobytes() for x in ims]
        self.assertEqual(len(set(masks)),6)
        for m in masks:
            self.assertEqual(set(m),{0,255});self.assertTrue(22<=m.count(255)<=180)
        self.assertEqual(ims[3].getpixel((9,8))[3],0)
    def test_fixture_pin_and_repeat(self):
        p=Path(os.environ['ORIGINS_OLD_3D'])
        reg=Path(os.environ['ORIGINS_OLD_CATALOG'])
        with tempfile.TemporaryDirectory() as td:
            tmp=Path(td);a=tmp/'a';b=tmp/'b'
            build(p,reg,a);build(p,reg,b)
            files=[x for x in a.rglob('*') if x.is_file()]
            self.assertEqual(len(files),9)
            for x in files:self.assertEqual(x.read_bytes(),(b/x.relative_to(a)).read_bytes())
            receipt=json.loads((a/'Warm-Drops-Witness.json').read_text())
            self.assertEqual({x['historic']['cmd'] for x in receipt},{430161,430162,430272,430291,430841,430842})
            self.assertTrue(all(x['review_only'] and x['old_png_sha256']!=x['new_png_sha256'] for x in receipt))
            fake=tmp/'mutated';fake.write_bytes(b'wrong')
            with self.assertRaises(ValueError):build(p,fake,tmp/'reject')
            self.assertFalse((tmp/'reject').exists())
