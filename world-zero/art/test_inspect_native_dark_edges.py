import unittest
from PIL import Image

from inspect_native_dark_edges import BACKGROUNDS, inspect


class DarkEdgeReview(unittest.TestCase):
    def test_missing_dark_edge_detected_separately_from_stock(self):
        im=Image.new('RGBA',(16,16))
        for x in range(3,13):
            for y in range(3,13):
                im.putpixel((x,y),BACKGROUNDS['dark_swatch']+(255,))
        x=inspect(im)
        self.assertEqual(x['dark_swatch']['totalEdgePixels'],36)
        self.assertEqual(x['dark_swatch']['edgePixelsNearToneUnder1_5'],36)
        self.assertEqual(x['stock_center']['edgePixelsNearToneUnder1_5'],0)

    def test_reject_soft_alpha_or_unlabeled_downsample(self):
        for im in (Image.new('RGBA',(32,32),'#010101'),Image.new('RGBA',(16,16),(0,0,0,200))):
            with self.assertRaises(ValueError):inspect(im)


if __name__=='__main__':
    unittest.main()
