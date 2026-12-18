"""Native-size sprite/identity checks, no model replacement or mounting."""
import os,unittest
from tempfile import TemporaryDirectory
from signature_sprite_redraw import *

def pix(b,scale=32):
    return Image.open(BytesIO(b)).convert('RGBA').resize((scale,scale),Image.Resampling.NEAREST)

class SignatureSprite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref=[Path(os.environ['SPRITE_'+word]) for word in ('WORLD','STONE','ARCHIVE','REGISTRY','EQUIPMENT')]
        cls.old=reference(*cls.ref)
        cls.new=assets()

    def test_exact_inventory_paths_only(self):
        expected={STONE,PEBBLE,*(WIND+('' if q=='idle' else '_'+q)+'.png' for q in STAGES)}
        self.assertEqual(set(self.new),expected)
        self.assertTrue(all(k.startswith('assets/') and '/textures/' in k for k in self.new))
        self.assertEqual(set(self.old),{'stonefist',*('windfeather_'+q for q in STAGES)})
        self.assertNotEqual(self.new[STONE],self.old['stonefist'])
        for q in STAGES:
            self.assertNotEqual(self.new[WIND+('' if q=='idle' else '_'+q)+'.png'],self.old['windfeather_'+q])

    def test_alpha_palette_and_margin(self):
        for k,b in self.new.items():
            im=pix(b);q=pix(b,16)
            self.assertEqual((im.size,im.mode),((32,32),'RGBA'))
            self.assertEqual(set(im.tobytes()[3::4]),{0,255})
            raw=q.tobytes()
            visible=[tuple(raw[i:i+4]) for i in range(0,len(raw),4) if raw[i+3]]
            self.assertGreaterEqual(len(visible),65,k)
            self.assertLessEqual(len(visible),155,k)
            self.assertLessEqual(len(set(visible)),16,k)
            left,top,right,bottom=q.getbbox()
            self.assertTrue(1<=left<right<=15 and 1<=top<bottom<=15,k)

    def test_recognizable_subshapes_at_native_16(self):
        # Saturation/lighting are not a proxy for recognition: check distinct
        # native-size masses and empty aperture on exact center rows.
        rock=pix(self.new[STONE],16); shield=pix(self.new[PEBBLE],16); bow=pix(self.new[WIND+'.png'],16)
        def width(im,r):return sum(im.getpixel((x,r))[3]!=0 for x in range(16))
        self.assertGreater(width(rock,8),width(rock,13)+4) # full knuckles vs narrow wrist
        self.assertGreater(width(shield,6),width(shield,13)+4) # broad slab vs pointed keel
        self.assertTrue(all(bow.getpixel((x,8))[3]==0 for x in range(8,12))) # string aperture
        self.assertGreater(bow.getpixel((12,8))[0],100) # real string cluster, not invisible
        silhouettes={pix(self.new[WIND+('' if q=='idle' else '_'+q)+'.png'],16).getchannel('A').tobytes() for q in STAGES}
        self.assertEqual(len(silhouettes),4) # actual distinct pull stages even at 16 px

    def test_deterministic_no_mount(self):
        with TemporaryDirectory() as t:
            a=Path(t)/'A.zip';b=Path(t)/'B.zip'
            export(*self.ref,a);export(*self.ref,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),set(self.new)|{'Sprite-Review-Proof.json'})
                p=json.loads(z.read('Sprite-Review-Proof.json'))
                self.assertEqual(p['windfeather']['cmd'],423202)
                self.assertEqual(p['stonefist']['historicalCMD'],423200)
                self.assertIsNone(p['pebbleGuard']['cmd'])
                self.assertFalse(p['automaticMount'] or p['existingModelGeometryChanged'])
if __name__=='__main__':unittest.main()
