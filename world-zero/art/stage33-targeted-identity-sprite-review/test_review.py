from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest,json
from PIL import Image
from io import BytesIO
from build import build,sha
@unittest.skipUnless(os.getenv('ORIGINS_COMPLETE_RESOURCE'),'exact merged source required')
class Review(unittest.TestCase):
 def test_exact_source_and_manual_alternatives(self):
  with TemporaryDirectory() as td:
   root=Path(td);src=Path(os.environ['ORIGINS_COMPLETE_RESOURCE']);a=root/'a.zip';b=root/'b.zip';p=build(src,a,root/'a.png');self.assertEqual(p,build(src,b,root/'b.png'));self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual((root/'a.png').read_bytes(),(root/'b.png').read_bytes())
   self.assertEqual(len(p['items']),14);self.assertEqual(len({r['candidateRGBA'] for r in p['items']}),14);self.assertTrue(all(r['candidateRGBA']!=r['historicalRGBA'] and r['historicalSelectionUnchanged'] for r in p['items']));self.assertFalse(p['mounted']);self.assertFalse(p['selectorsAssigned']);self.assertFalse(p['visualApproval']);self.assertEqual(sum(r['candidateNativeSize']==32 for r in p['items']),1)
   with ZipFile(a) as z:
    for r in p['items']:
     slug=r['identity'].split(':')[1].replace('/','_');old=Image.open(BytesIO(z.read(slug+'/old.png'))).convert('RGBA');new=Image.open(BytesIO(z.read(slug+'/alternative.png'))).convert('RGBA');self.assertEqual(sha(old.tobytes()),r['historicalRGBA']);self.assertEqual(sha(new.tobytes()),r['candidateRGBA']);self.assertEqual(new.size,(r['candidateNativeSize'],)*2);self.assertEqual(new.getchannel('A').getextrema(),(0,255));self.assertTrue(min(new.getbbox()[:2])>0 and max(new.getbbox()[2:])<new.width)
   bad=root/'bad';bad.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact complete'):build(bad,root/'bad.zip',root/'bad.png')
if __name__=='__main__':unittest.main()
