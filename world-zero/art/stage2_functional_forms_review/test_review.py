import json,os,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));PIN='9ab8cb57ca2891cfe843b02b7e324d471a0d82e10c05baa2349a62b06b7b92df'
class FunctionalForms(unittest.TestCase):
 def test_exact_deterministic_geometry_and_native_icon(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['family'] for i in r['items']],['F019','F021','F023'])
   self.assertEqual([i['catalogSlotWitness'] for i in r['items']],['Relic']*3)
   self.assertEqual([i['cuboids'] for i in r['items']],[35,32,44])
   self.assertEqual([i['physicalComponents'] for i in r['items']],[[35],[32],[44]])
   self.assertTrue(all(i['guiMargin']>=.72 and i['faces']==i['cuboids']*6 and i['catalogApprovalState']=='agent_reviewed' for i in r['items']))
   self.assertFalse(r['runtimeChanged']);self.assertFalse(r['mountAuthorized']);self.assertFalse(r['nativeClientObserved']);self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
 def test_actual_signed_concept_geometry(self):
  s=json.loads((HERE/'manual.json').read_text())['studies']
  self.assertEqual(len([p for p in s[1]['parts'] if 'broad cut base' in p[0]]),3)
  self.assertEqual(len([p for p in s[1]['parts'] if 'splayed dark shell valve' in p[0]]),2)
  self.assertEqual(len([p for p in s[2]['parts'] if 'Upper small ivory peg' in p[0]]),6)
  self.assertEqual(len([p for p in s[2]['parts'] if 'Taut silk warp' in p[0]]),6)
  self.assertEqual(len([p for p in s[2]['parts'] if 'Woven frosted weft strip' in p[0]]),6)
if __name__=='__main__':unittest.main()
