import os,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
class LateWeaponForms(unittest.TestCase):
 def test_source_and_exact_repeat(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),'341d0b41b8149aa9887a99bbc548479e74ce7d0eb727b9e39ff1863ac40a5c10')
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['family'] for i in r['items']],['F054','F030','F036','F090'])
   self.assertEqual([i['physicalComponents'] for i in r['items']],[[11,11],[17],[22],[18]])
   variants=[v for i in r['items'] for v in i['variants']]
   self.assertEqual([v['cuboids'] for v in variants],[22,11,11,17,22,18])
   self.assertTrue(all(v['faces']==6*v['cuboids'] and v['guiMargin']>=.72 for v in variants))
   self.assertGreaterEqual(r['items'][0]['pairClearance'],.65)
   self.assertTrue(all(i['catalogSlotWitness']=='Weapon' and i['catalogApproval']=='agent_reviewed' for i in r['items']))
   for k in ('mountAuthorized','runtimeChanged','nativeClientObserved'):self.assertFalse(r[k])
   self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
if __name__=='__main__':unittest.main()
