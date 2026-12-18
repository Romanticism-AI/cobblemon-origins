import hashlib,json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image
from archived_tailor_native16 import GRIDS,at16,build
class ArchiveTailorCompanion(unittest.TestCase):
    def test_art(self):
        images=[at16(k) for k in GRIDS]
        self.assertEqual(len(set(x.getchannel('A').tobytes() for x in images)),6)
        for x in images:
            self.assertEqual(x.size,(16,16))
            self.assertEqual(set(x.getchannel('A').tobytes()),{0,255})
        self.assertEqual(at16(4130).getpixel((7,3))[3],0)
    def test_exact_winner_and_repeated_package_sources(self):
        old=Path(os.environ['ORIGINS_OLD_3D']);previous=Path(os.environ['ORIGINS_TAILOR_WINNER'])
        with TemporaryDirectory() as tmp:
            p=Path(tmp);a=p/'a';b=p/'b';build(old,previous,a);build(old,previous,b)
            files=[f for f in a.rglob('*') if f.is_file()];self.assertEqual(len(files),9)
            for f in files:self.assertEqual(f.read_bytes(),(b/f.relative_to(a)).read_bytes())
            with ZipFile(previous) as z:
                receipt=json.loads((a/'Tailor-Native16-Pins.json').read_text())
                self.assertEqual(receipt['semantic_states'],6)
                for w in receipt['items']:
                    k=w['historic']['code'];h=hashlib.sha256(z.read(f'loose-textures/{k}.png')).hexdigest()
                    self.assertEqual(h,w['editable32_unchanged_sha256'])
            with self.assertRaises(ValueError):build(old,old,p/'reject')
