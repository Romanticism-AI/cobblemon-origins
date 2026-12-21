import os,tempfile,unittest
from pathlib import Path
from export import export,originals
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
class ExactGuiFit(unittest.TestCase):
 def test_repair_only_two_actual_clips_and_repeat(self):
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';x=export(CAT,a);self.assertEqual(x,export(CAT,b));self.assertEqual(len(x['items']),2)
   self.assertEqual([i['prior']['exactDeclaredZyxMargin'] for i in x['items']],[-.70758,-2.42569])
   for i in x['items']:
    self.assertGreaterEqual(i['corrected']['sixEulerWorstMargin'],.72);self.assertTrue(i['exactAllNonGui'])
   self.assertFalse(any((a/'stonefist_gauntlets_pair').rglob('*.json')));self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
if __name__=='__main__':unittest.main()
