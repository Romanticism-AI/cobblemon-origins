import unittest,tempfile,os,json
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));PIN='b80984746e61759f97438d56d3f6e8e2d18e2c07c690a1397a26b24909543002'
class EarlyEquipmentV3(unittest.TestCase):
 def test_exact_reproduction(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['family'] for i in r['items']],['F007','F010','F013'])
   self.assertEqual([i['cuboids'] for i in r['items']],[20,27,36])
   self.assertEqual([sorted(i['physicalComponents']) for i in r['items']],[[4,16],[27],[36]])
   self.assertTrue(all(i['guiMargin']>=.72 and i['faces']==i['cuboids']*6 for i in r['items']))
   self.assertFalse(r['runtimeChanged']);self.assertFalse(r['mountAuthorized']);self.assertFalse(r['nativeClientObserved'])
   self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
 def test_exact_visor_gui_vs_non_gui(self):
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/'out';export(CAT,out)
   source=json.loads((HERE/'manual.json').read_text());s=source['studies'][2];j=json.loads(next((out/'F013').rglob('form.json')).read_text())
   self.assertEqual(j['display']['gui']['rotation'],[12,158,0])
   for k,(r,tr,sc) in s['display'].items():
    if k!='gui':self.assertEqual(j['display'][k],{'rotation':r,'translation':tr,'scale':[sc]*3})
if __name__=='__main__':unittest.main()
