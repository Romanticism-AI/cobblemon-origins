from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
import os,unittest
from build import build,sha
@unittest.skipUnless(os.getenv('ORIGINS_COMPLETE_RESOURCE') and os.getenv('ORIGINS_PRIOR_14'),'exact old and comparison sources required')
class Review(unittest.TestCase):
 def test_exact_prior_pixels_and_new32_independent(self):
  with TemporaryDirectory() as td:
   p=Path(td);source=Path(os.environ['ORIGINS_COMPLETE_RESOURCE']);prior=Path(os.environ['ORIGINS_PRIOR_14']);a=p/'a.zip';b=p/'b.zip';j=build(source,prior,a,p/'a.png');self.assertEqual(j,build(source,prior,b,p/'b.png'));self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual((p/'a.png').read_bytes(),(p/'b.png').read_bytes());self.assertFalse(j['mounted']);self.assertFalse(j['visualApproval']);self.assertFalse(j['selectorsAssigned']);self.assertEqual(len(j['items']),6);self.assertEqual(len({r['new32RGBA']for r in j['items']}),6)
   with ZipFile(a) as z:
    for r in j['items']:
     name=r['identity'].split(':')[1].replace('/','_');self.assertTrue(r['historicalSelectionUnchanged']);self.assertNotIn(r['new32RGBA'],(r['oldRGBA'],r['priorAlternativeRGBA']));
     for file,key in [('old.png','oldRGBA'),('prior_alternative.png','priorAlternativeRGBA'),('new32.png','new32RGBA')]:
      im=Image.open(BytesIO(z.read(name+'/'+file))).convert('RGBA');self.assertEqual(sha(im.tobytes()),r[key]);
      if file=='new32.png':self.assertEqual(im.size,(32,32));self.assertEqual(im.getchannel('A').getextrema(),(0,255));self.assertTrue(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<32)
if __name__=='__main__':unittest.main()
