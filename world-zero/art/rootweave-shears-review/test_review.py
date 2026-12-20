import unittest
from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image
from io import BytesIO
import json
import export
import model

class Review(unittest.TestCase):
    def test_original_icon_and_distinct_references(self):
        new=export.icon();old1,old2=export.references()
        self.assertEqual(sha256(new.tobytes()).hexdigest(),'a1c0a3f4633bb55ff5230fe5bedb786e65283752deb955931b0675c325f0eb04')
        self.assertNotEqual(new.resize((16,16),Image.Resampling.NEAREST).tobytes(),old1.tobytes())
        self.assertNotEqual(new.resize((16,16),Image.Resampling.NEAREST).tobytes(),old2.tobytes())
    def test_rotated_model_valid_and_no_selector(self):
        bb,game,tex=model.model()
        self.assertEqual(len(bb['elements']),20);self.assertEqual(len(game['elements']),20)
        self.assertEqual(Image.open(BytesIO(tex)).size,(64,64))
        for b,g in zip(bb['elements'],game['elements'],strict=True):
            self.assertEqual(b['rotation'][2],g['rotation']['angle'])
            self.assertEqual(b['origin'],g['rotation']['origin'])
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'out';model.write(out)
            self.assertEqual({p.name for p in out.iterdir()},{'Rootweave-Shears.bbmodel','rootweave.json','rootweave.png','rootweave_icon.png','review.json'})
            self.assertFalse(json.loads((out/'review.json').read_text())['packMounted'])

if __name__=='__main__':unittest.main()
