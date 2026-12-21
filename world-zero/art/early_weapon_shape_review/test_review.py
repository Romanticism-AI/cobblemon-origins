import json,os,unittest,tempfile
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,build,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'))
PIN='4c0cfef9d8a919af57eee0090527dc41418ab041c1198a0586109b86a9a0c086'
class EarlyWeaponShapeReview(unittest.TestCase):
 def test_exact_source_and_outputs(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'first';b=Path(t)/'second';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertFalse(r['mountAuthorized']);self.assertFalse(r['runtimeChanged']);self.assertFalse(r['nativeClientObserved'])
   self.assertEqual([i['family'] for i in r['items']],['F005','F006','F012'])
   self.assertEqual([i['physicalComponents'] for i in r['items']],[[18],[12,12],[22]])
   self.assertEqual([len(i['variants']) for i in r['items']],[1,3,1]);self.assertGreater(r['items'][1]['pairClearance'],.5)
   self.assertEqual(r['items'][2]['sourceNameStatus'],'archival_slot')
   self.assertTrue(all(v['minGuiMargin']>=.72 and v['faces']==v['cuboids']*6 for i in r['items'] for v in i['variants']))
   self.assertFalse(any(a.rglob('pack.mcmeta')));self.assertFalse(any(a.rglob('overrides.json')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(0<v<31 for v in im.getbbox()[:2]))
    self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
 def test_archive_mismatch_and_disconnected_geometry_refused(self):
  d=json.loads((HERE/'manual.json').read_text())
  with tempfile.TemporaryDirectory() as t:
   s=d['studies'][0];s['sourceSHA256']='0'*64
   with self.assertRaisesRegex(ValueError,'archive pins'):build(s,Path(t)/'reject')
   s=json.loads((HERE/'manual.json').read_text())['studies'][0];s['parts'].append(['isolated','bad','wood',[1,1,1],[2,2,2],0,[1.5,1.5,1.5]])
   with self.assertRaisesRegex(ValueError,'physical component'):build(s,Path(t)/'reject2')
if __name__=='__main__':unittest.main()
