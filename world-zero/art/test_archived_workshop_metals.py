import os,json
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
import unittest
from archived_workshop_metals import LABELS,draw,scale,build
class HistoricWorkshop(unittest.TestCase):
    def test_families_literally_have_nine_distinct_masks_per_size(self):
        for n in (16,32):
            images=[draw(k,n) for k in LABELS]
            self.assertEqual(len(set(x.getchannel('A').tobytes() for x in images)),9)
            for im in images:
                self.assertEqual(im.size,(n,n))
                self.assertEqual(set(im.getchannel('A').tobytes()),{0,255})
        for k in LABELS:self.assertNotEqual(draw(k,16).tobytes(),scale(draw(k,32),16).tobytes())
        for k in (4140,4141,4142):
            self.assertEqual(draw(k,16).getpixel((8,8))[3],0)
    def test_exact_archive_witnesses_repeat_and_fail_closed(self):
        old=Path(os.environ['ORIGINS_OLD_3D']);cat=Path(os.environ['ORIGINS_OLD_CATALOG'])
        with TemporaryDirectory() as td:
            root=Path(td);a=root/'one';b=root/'two'
            build(old,cat,a);build(old,cat,b)
            fs=[f for f in a.rglob('*') if f.is_file()];self.assertEqual(len(fs),21)
            for file in fs:self.assertEqual(file.read_bytes(),(b/file.relative_to(a)).read_bytes())
            proof=json.loads((a/'Workshop-Metals-Witness.json').read_text())
            self.assertEqual((proof['semantic_states'],proof['authored_textures']),(9,18))
            expected={430000+k for k in LABELS}
            self.assertEqual({x['history']['cmd'] for x in proof['items']},expected)
            with self.assertRaises(ValueError):build(old,old,root/'reject')
            self.assertFalse((root/'reject').exists())
