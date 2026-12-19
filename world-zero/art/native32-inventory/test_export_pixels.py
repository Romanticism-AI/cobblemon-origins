from copy import deepcopy
import json
from pathlib import Path
import unittest

from PIL import Image
from export_pixels import check_component, image_of, ORDER

ROOT = Path(__file__).resolve().parent

class PixelGridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.designs = json.loads((ROOT / "pixels.json").read_text())

    def test_catalog_and_lossless_exports(self):
        self.assertEqual(set(self.designs), set(ORDER))
        for key, spec in self.designs.items():
            with self.subTest(key=key), Image.open(ROOT / "sprites" / (key + ".png")) as actual:
                expected = image_of(spec)
                self.assertEqual((actual.format, actual.mode, actual.size), ("PNG", "RGBA", (32, 32)))
                self.assertEqual(set(actual.getchannel("A").tobytes()), {0, 255})
                self.assertEqual(actual.tobytes(), expected.tobytes())
                check_component(actual)

    def test_grid_size_and_edge_rejection(self):
        original = self.designs[ORDER[0]]
        short = deepcopy(original)
        short["grid"].pop()
        with self.assertRaisesRegex(ValueError, "exactly 32"):
            image_of(short)
        cut = deepcopy(original)
        cut["grid"][0] = next(iter(cut["palette"])) + "." * 31
        with self.assertRaisesRegex(ValueError, "edge contact"):
            image_of(cut)

    def test_detached_pixels_rejected(self):
        original = image_of(self.designs[ORDER[0]])
        original.putpixel((1, 1), (128, 10, 20, 255))
        with self.assertRaisesRegex(ValueError, "Detached pixels"):
            check_component(original)

if __name__ == "__main__":
    unittest.main()
