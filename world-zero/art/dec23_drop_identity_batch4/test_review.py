from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,unittest
from export_batch4 import review,EXPECTED,h,HERE,BASE
class Test(unittest.TestCase):
 def test_exact_texture_only_and_immutable_prior(self):
  prior=Path(os.environ['ORIGINS_PRIOR_DROP_ART']);before=h(prior.read_bytes())
  self.assertEqual(before,BASE)
  with TemporaryDirectory() as t:
   path=Path(t)
   a=review(prior,HERE/'manual.json',path/'a');b=review(prior,HERE/'manual.json',path/'b')
   self.assertEqual(a,b);self.assertEqual(a['candidateTextureCount'],10);self.assertEqual(a['priorTextureCount'],153)
   self.assertEqual({r['id'] for r in a['records']},EXPECTED)
   self.assertFalse(any(a[k] for k in ('mounted','visualApproved','nativeClientObserved','overlayInstallableStandalone','overlayContainsModels')))
   with ZipFile(path/'a'/'TexturePatch-OFF.zip') as z,ZipFile(prior) as old:
    self.assertEqual(set(z.namelist()),{r['path'] for r in a['records']})
    for r in a['records']:
     self.assertEqual(h(z.read(r['path'])),r['candidatePNG']);self.assertEqual(h(old.read(r['path'])),r['priorPNG'])
     self.assertNotEqual(r['candidatePNG'],r['priorPNG'])
   self.assertEqual(before,h(prior.read_bytes()))
if __name__=='__main__':unittest.main()
