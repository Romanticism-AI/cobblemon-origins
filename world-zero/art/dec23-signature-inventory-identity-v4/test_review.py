import io,os,sys,tempfile,unittest,json
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from build import build,EXPECTED,h
from pixels import make
HERE=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_exact_historical_sources_and_reproducibility(self):
  sources=Path(os.environ['ORIGINS_SIGNATURE_SOURCES']);choices=HERE.parent/'stage33_signature_pack_review/choices.json';prior=choices.read_bytes()
  with tempfile.TemporaryDirectory()as d:
   a,b=Path(d)/'one',Path(d)/'two';p=build(choices,sources,a);build(choices,sources,b);self.assertEqual((a/'Six-Signature-Inventory-OFF.zip').read_bytes(),(b/'Six-Signature-Inventory-OFF.zip').read_bytes());self.assertEqual(choices.read_bytes(),prior);self.assertEqual(len(p['records']),6)
   with ZipFile(a/'Six-Signature-Inventory-OFF.zip')as z:
    self.assertEqual(set(z.namelist()),{'Proof.json'}|{'review-only/inventory/'+k+'.png'for k in EXPECTED});self.assertEqual(json.loads(z.read('Proof.json')),json.loads((a/'Proof.json').read_bytes()))
    for r in p['records']:
     key=r['identity'].split('/')[-1];im=Image.open(io.BytesIO(z.read('review-only/inventory/'+key+'.png'))).convert('RGBA');self.assertEqual(h(im.tobytes()),r['candidateRGBA']);self.assertFalse(r['visualApproved']);self.assertFalse(r['selectedChanged'])
 def test_actual_negative_space(self):
  # Closed rectangular shield hand opening and both separate ring openings
  # are actually transparent native pixels, rather than painted dark areas.
  s=make('hewn_shelter');self.assertTrue(all(s.getpixel((x,y))[-1]==0 for x in range(11,15) for y in range(11,16)))
  m=make('mitosis_lens');self.assertTrue(all(m.getpixel((x,y))[-1]==0 for x in range(8,11)for y in range(9,16)))
  self.assertTrue(all(m.getpixel((x,y))[-1]==0 for x in range(21,24)for y in range(9,16)))
if __name__=='__main__':unittest.main()
