from collections import deque
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
import unittest
from material_inventory_review_v4 import ART,image,build

class MaterialArt(unittest.TestCase):
    def test_exact_connected_manual_pixels(self):
        for key,spec in ART.items():
            im=image(key);self.assertEqual(im.size,(32,32));self.assertEqual(im.getbbox(),spec['bounds'])
            opaque={(x,y) for y in range(32) for x in range(32) if im.getpixel((x,y))[3]}
            self.assertEqual(len(opaque),spec['count'])
            seen={next(iter(opaque))};q=deque(seen)
            while q:
                x,y=q.popleft()
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        p=x+dx,y+dy
                        if p in opaque and p not in seen:seen.add(p);q.append(p)
            self.assertEqual(seen,opaque)
    def test_review_only_files_and_no_model_fallback_change(self):
        with TemporaryDirectory() as d:
            a=Path(d)/'a.zip';b=Path(d)/'b.zip'
            self.assertEqual(build(a),build(b))
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'raven_down.png','blackglass_rivet.png','raven_down-pixel-grid.json','blackglass_rivet-pixel-grid.json','Art-Review-Proof.json'})

if __name__=='__main__':unittest.main()
