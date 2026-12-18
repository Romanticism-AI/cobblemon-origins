from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image
from pixel_studio_seed import STUDIES,bake,connected,glyph

class PixelStudio(unittest.TestCase):
    def test_native_four_connected_and_zero_soft_edges(self):
        for key,_,rows,palette,_ in STUDIES:
            with self.subTest(item=key):
                img=glyph(rows,palette)
                self.assertEqual(img.size,(16,16))
                self.assertEqual(set(img.getchannel('A').tobytes()),{0,255})
                self.assertTrue(connected(img))
                self.assertEqual(len({rgba for _,rgba in img.getcolors() if rgba[3]}),len(palette))

    def test_two_exports_match_and_never_create_a_resource_pack(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            bake(root/'one')
            bake(root/'two')
            self.assertEqual({p.name for p in (root/'one').iterdir()},
                {*[name+'_16.png' for name,*_ in STUDIES],'Pixel-Studio-Native-Scale.png'})
            for p in (root/'one').iterdir():
                self.assertEqual(p.read_bytes(),(root/'two'/p.name).read_bytes())

if __name__=='__main__':
    unittest.main()
