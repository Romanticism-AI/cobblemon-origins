import os,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));PIN='325ad71ec579f57674230e07674700ef9b4527f1ffbd95e8ef2c358329f238ba'
class WearableFormReview(unittest.TestCase):
 def test_exact_signed_wearables_and_model_openings(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'one';b=Path(t)/'two';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['family'] for i in r['items']],['F020','F025','F050','F052'])
   self.assertEqual([i['catalogSlotWitness'] for i in r['items']],['Chest','Chest','Head','Head'])
   self.assertEqual([i['cuboids'] for i in r['items']],[29,42,27,22])
   self.assertTrue(all(i['physicalComponents']==[i['cuboids']] and len(i['apertures'])>=27 and i['guiMargin']>=.72 and i['faces']==i['cuboids']*6 and not i['wearableArmorGeometryProved'] and not i['prior3DSource'] for i in r['items']))
   self.assertFalse(r['mountAuthorized']);self.assertFalse(r['runtimeChanged']);self.assertFalse(r['nativeClientObserved'])
   self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
if __name__=='__main__':unittest.main()
