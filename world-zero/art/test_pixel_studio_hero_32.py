import unittest
from PIL import Image

from pixel_studio_hero_32 import HERO, paint32
from pixel_studio_seed import glyph


class HeroArt(unittest.TestCase):
    def test_two_native_views_are_independent_not_doubled_pixels(self):
        for ident,_,high_rows,high_pal,previous in HERO:
            with self.subTest(ident=ident):
                _,_,low_rows,low_pal,_=next(x for x in previous if x[0]==ident)
                low=glyph(low_rows,low_pal)
                high=paint32(high_rows,high_pal)
                self.assertEqual(high.size,(32,32))
                self.assertEqual(set(high.getchannel('A').tobytes()),{0,255})
                self.assertNotEqual(high.tobytes(),low.resize((32,32),Image.Resampling.NEAREST).tobytes())
                self.assertNotEqual(high.getchannel('A').tobytes(),
                    low.getchannel('A').resize((32,32),Image.Resampling.NEAREST).tobytes())


if __name__=='__main__':
    unittest.main()
