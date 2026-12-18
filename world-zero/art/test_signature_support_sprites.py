"""Four art identities, no carriers/texture atlases, dry exact structural checks."""
from collections import Counter
import os,unittest
from tempfile import TemporaryDirectory
from signature_support_sprites import *

def low(raw):return Image.open(BytesIO(raw)).convert('RGBA').resize((16,16),Image.Resampling.NEAREST)
def width(img,y):return sum(bool(img.getpixel((x,y))[3]) for x in range(16))

class Support(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args=[Path(os.environ['SUPPORT_'+k]) for k in ('WORLD','ARCHIVE','REGISTRY')]
        cls.old=baselines(*cls.args)
        cls.new=art()

    def test_exact_approved_aliases_retire_only_flat_pngs(self):
        self.assertEqual(set(self.old),{i[4] for i in ITEMS})
        self.assertEqual(set(self.new),{i[5] for i in ITEMS})
        for i in ITEMS:
            self.assertNotEqual(self.old[i[4]],self.new[i[5]])
            self.assertTrue(i[5].endswith(('_icon.png','_sprite_32.png')))
        self.assertTrue(all('/models/' not in p and 'assets/minecraft/' not in p for p in self.new))

    def test_native_32_16_margins_and_shading_groups(self):
        for p,b in self.new.items():
            im=Image.open(BytesIO(b))
            self.assertEqual(im.mode,'RGBA')
            self.assertEqual(im.size,(32,32))
            self.assertEqual(set(im.tobytes()[3::4]),{0,255})
            sample=low(b)
            left,top,right,bottom=sample.getbbox()
            self.assertTrue(0<left<right<16 and 0<top<bottom<16,p)
            raw=sample.tobytes()
            visible=[tuple(raw[i:i+4]) for i in range(0,len(raw),4) if raw[i+3]]
            self.assertTrue((70 if "lullaby" in p else 85)<=len(visible)<=145,p)
            self.assertTrue(7<=len(set(visible))<=24,p)

    def test_recognition_masses_at_native_16(self):
        microphone,ribbon,mantle,visor=map(low,self.new.values())
        self.assertGreater(width(microphone,5),width(microphone,13)+4)
        self.assertEqual(microphone.getpixel((9,8))[3],0) # open sectional yoke
        self.assertTrue(all(ribbon.getpixel((x,4))[3]==0 for x in (6,7,8,9))) # open hammered ring
        self.assertGreater(width(ribbon,8),width(ribbon,4)+7) # broad knot wings
        self.assertEqual(mantle.getpixel((8,3))[3],0) # collar
        self.assertEqual(mantle.getpixel((6,13))[3],0) # first visible fold separation
        self.assertTrue(visor.getpixel((4,7))[0]>140 and visor.getpixel((11,7))[0]>140)
        self.assertTrue(visor.getpixel((7,11))[3]==0 and visor.getpixel((8,11))[3]==0)

    def test_byte_reproducibility_and_no_autoload(self):
        with TemporaryDirectory() as d:
            a,b=(Path(d)/n for n in ('a.zip','b.zip'))
            export(*self.args,a);export(*self.args,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'Sprite-Proof.json',*self.new})
                proof=json.loads(z.read('Sprite-Proof.json'))
                self.assertFalse(proof['mountable'] or proof['clientVerified'])
                for row in proof['items']:self.assertEqual(digest(z.read(row['icon'])),row['newFlatPngSha256'])
if __name__=='__main__':unittest.main()
