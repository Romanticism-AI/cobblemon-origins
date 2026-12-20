from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import export
import model
from PIL import Image
from io import BytesIO
import json

class Review(unittest.TestCase):
    def test_original_pixels_and_connected_open_clamp(self):
        im=export.icon();self.assertEqual(export.silhouette(im),461)
        self.assertEqual(sha256(im.tobytes()).hexdigest(),'2c4a3b1b85df2529c90ace5acc4cf8a27ef1e8d71a9b440edee3ae8c4b04b671')
        bb,item,tex,gap=model.model()
        self.assertEqual((len(bb['elements']),len(item['elements']),gap),(23,23,1.32))
        self.assertEqual(Image.open(BytesIO(tex)).size,(64,64))
        self.assertEqual(set(bb['display']),set(item['display']))
        for cube,block in zip(bb['elements'],item['elements'],strict=True):
            self.assertEqual((cube['from'],cube['to']),(block['from'],block['to']))
            for face in cube['faces']:
                self.assertEqual(block['faces'][face]['uv'],[x/4 for x in cube['faces'][face]['uv']])
    def test_export_has_no_pack_or_dispatch(self):
        with TemporaryDirectory() as temp:
            out=Path(temp)/'model'
            model.write(out)
            self.assertEqual({p.name for p in out.iterdir()},{'Cistern-Clamp.bbmodel','cistern_clamp.json','cistern_clamp.png','cistern_clamp_icon.png','model-review.json'})
            data=json.loads((out/'model-review.json').read_text())
            self.assertFalse(data['packMounted']); self.assertFalse(data['selectorChanged'])

if __name__=='__main__':unittest.main()
