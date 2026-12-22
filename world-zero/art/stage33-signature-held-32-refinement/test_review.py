from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
import os,unittest
from build import build,sha
@unittest.skipUnless(os.getenv('ORIGINS_SIGNATURE_SOURCES'),'exact historical source reconstruction required')
class Review(unittest.TestCase):
 def test_exact_held_labels_and_original_native32(self):
  with TemporaryDirectory() as td:
   p=Path(td);source=Path(os.environ['ORIGINS_SIGNATURE_SOURCES']);a=p/'a.zip';b=p/'b.zip';j=build(source,a,p/'a.png');self.assertEqual(j,build(source,b,p/'b.png'));self.assertEqual(a.read_bytes(),b.read_bytes());self.assertFalse(j['selectorsAssigned']);self.assertFalse(j['mounted']);self.assertFalse(j['visualApproval']);self.assertEqual(len(j['items']),2)
   with ZipFile(a) as z:
    for r in j['items']:
     self.assertEqual(r['oldMode'],'hold');self.assertFalse(r['historicalAliasBound']);self.assertTrue(r['historicalSelectionUnchanged']);self.assertNotIn(r['newRGBA'],r['historicalReferenceHashes']);n=len(r['historicalReferenceHashes']);slug=r['identity'].split('/')[1];im=Image.open(BytesIO(z.read(slug+'/'+str(n)+'.png'))).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertEqual(sha(im.tobytes()),r['newRGBA']);self.assertEqual(im.getchannel('A').getextrema(),(0,255));self.assertTrue(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<32)
if __name__=='__main__':unittest.main()
