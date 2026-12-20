from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest,json
from PIL import Image
from io import BytesIO
import export

class Review(unittest.TestCase):
    def test_exact_pixel_and_connected_static_draw_states(self):
        ico=export.icon()
        self.assertEqual(sha256(ico.tobytes()).hexdigest(),'01a9845c50ecdc04f105412b47da341d2fdc5ea25e5dbf340ee9d95287abeffa')
        for state,size in (('idle',23),('draw',25)):
            bb,game,tex=export.model(state)
            self.assertEqual(len(bb['elements']),size);self.assertEqual(len(game['elements']),size)
            self.assertEqual(Image.open(BytesIO(tex)).size,(64,64))
            for b,g in zip(bb['elements'],game['elements'],strict=True):
                self.assertEqual(b['rotation'][2],g['rotation']['angle'])
                self.assertEqual(b['origin'],g['rotation']['origin'])
    def test_export_is_not_a_pack(self):
        with TemporaryDirectory() as temp:
            out=Path(temp)/'out';export.write(out)
            proof=json.loads((out/'proof.json').read_text())
            self.assertFalse(proof['mounted']);self.assertTrue(proof['staticLimbs'])
            self.assertFalse(any(p.name=='pack.mcmeta' or p.name.startswith('bow.json') for p in out.iterdir()))
if __name__=='__main__':unittest.main()
