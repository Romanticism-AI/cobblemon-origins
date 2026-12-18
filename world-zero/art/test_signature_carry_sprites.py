"""Check pinned native inventory art and unchanged established model references."""
import os,unittest
from tempfile import TemporaryDirectory
from signature_carry_sprites import *

def half(b):return Image.open(BytesIO(b)).convert('RGBA').resize((16,16),Image.Resampling.NEAREST)
def width(img,y):return sum(bool(img.getpixel((x,y))[3]) for x in range(16))

class Carry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args=[Path(os.environ['CARRY_'+k]) for k in ('WORLD','ARCHIVE','REGISTRY')]
        cls.old=baselines(*cls.args);cls.new=art()

    def test_exact_known_art_owners_only(self):
        self.assertEqual(set(self.new),{row[6] for row in ITEMS})
        for row in ITEMS:
            self.assertNotEqual(self.old[row[5]]['bytes'],self.new[row[6]])
            held=self.old[row[5]]['referenceModel']
            self.assertTrue(held['elements'])
            self.assertTrue(self.old[row[5]]['existingDisplayContexts'])
            self.assertEqual(digest(json.dumps(held,sort_keys=True).encode()),
                             self.old[row[5]]['existingModelSha256'])

    def test_binary_alpha_muted_palette_at_both_sizes(self):
        self.assertTrue(all('/models/' not in p and 'assets/minecraft/' not in p for p in self.new))
        for path,b in self.new.items():
            n=Image.open(BytesIO(b))
            self.assertEqual((n.mode,n.size),('RGBA',(32,32)))
            self.assertEqual(set(n.tobytes()[3::4]),{0,255})
            i=half(b); l,t,r,s=i.getbbox()
            self.assertTrue(1<=l<r<=15 and 1<=t<s<=15,path)
            raw=i.tobytes()
            lit=[tuple(raw[k:k+4]) for k in range(0,len(raw),4) if raw[k+3]]
            self.assertTrue(59<=len(lit)<=110,path)
            self.assertTrue(8<=len(set(lit))<=24,path)

    def test_carry_silhouettes_have_distinct_masses_and_apertures(self):
        mace,ring,scepter,pendant=map(half,self.new.values())
        self.assertGreater(width(mace,7),width(mace,13)+4)
        self.assertTrue(all(ring.getpixel((x,8))[3]==0 for x in range(4,11)))
        self.assertTrue(ring.getpixel((12,3))[2]>ring.getpixel((12,3))[0])
        self.assertTrue(all(scepter.getpixel((x,6))[3]==0 for x in (9,10)))
        self.assertGreater(width(scepter,4),width(scepter,13)+3)
        self.assertTrue(all(pendant.getpixel((x,5))[3]==0 for x in range(5,11)))
        self.assertTrue(pendant.getpixel((8,11))[0]>pendant.getpixel((8,11))[2])
        self.assertGreater(width(pendant,11),width(pendant,14)+4)

    def test_byte_reproducible_no_binding_or_model_changes(self):
        with TemporaryDirectory() as d:
            a,b=(Path(d)/n for n in ('a.zip','b.zip'))
            export(*self.args,a);export(*self.args,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'Sprite-Proof.json',*self.new})
                proof=json.loads(z.read('Sprite-Proof.json'))
                self.assertFalse(any(proof[k] for k in ('mounted','modelsChanged','defaultRoutingChanged','nativeClientTested')))
                rows={row['item']:row for row in proof['items']}
                self.assertEqual((rows['Rift Ring']['privateCarrier'],rows['Rift Ring']['existingPrivateCMD']),
                                 ('minecraft:amethyst_shard',427007))
                self.assertTrue(all('existingPrivateCMD' not in rows[k] for k in rows.keys()-{'Rift Ring'}))
if __name__=='__main__':unittest.main()
