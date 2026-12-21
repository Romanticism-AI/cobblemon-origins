import json,tempfile,os,unittest
from hashlib import sha256
from pathlib import Path
from PIL import Image
from export import export,HERE
from correct_archived_gui import export as fit
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));PIN='02092fb4ede05835df646a4ae8871fe2178934098f34c5edcdcb7b52cec32b41'
class EarlyGuardianReview(unittest.TestCase):
 def test_exact_four_and_legacy_protection(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['name'] for i in r['items']],['Boulder Mace','Stonefist Gauntlets','Starweaver Mace','Lunar Aegis'])
   self.assertEqual([i['legacyPreProfileRevision'] for i in r['items']],[False,False,True,True])
   self.assertEqual([i['cuboids'] for i in r['items']],[25,28,18,28])
   self.assertEqual([i['sourceNameStatus'] for i in r['items']],['archival_slot']*2+['slot_before_profile_revision']*2)
   self.assertTrue(all(i['guiMargin']>=.72 and i['faces']==i['cuboids']*6 for i in r['items']))
   self.assertTrue(all(i['beforeGuiMargin'] is None for i in r['items'] if i['legacyPreProfileRevision']))
   self.assertFalse(r['mountAuthorized']);self.assertFalse(r['runtimeChanged']);self.assertFalse(r['nativeClientObserved'])
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
 def test_separate_archived_fit_only(self):
  with tempfile.TemporaryDirectory() as t:
   r=fit(Path(t)/'fit');self.assertEqual([i['cuboids'] for i in r['items']],[30,27])
   self.assertTrue(all(i['oldGeometryAndFaceUVExact'] and i['heldPosesExact'] and i['oldGuiMargin']<0 and i['correctedGuiMargin']>=.72 for i in r['items']))
   self.assertFalse(r['runtimeChanged'])
if __name__=='__main__':unittest.main()
