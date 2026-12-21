import json,os,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from PIL import Image
from export import export,HERE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));PIN='fb5b7f6e1cb8a149374f22ee77ba3a12a8afac57e015a2724a54e3fc40db89ad'
class ExactRelicReview(unittest.TestCase):
 def test_exact_deterministic_geometry_and_icon(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,a);self.assertEqual(r,export(CAT,b))
   self.assertEqual([i['family'] for i in r['items']],['F014','F016','F018'])
   self.assertEqual([i['catalogSlotWitness'] for i in r['items']],['Relic','Shield','Relic'])
   self.assertEqual([i['cuboids'] for i in r['items']],[30,36,22])
   self.assertEqual([i['physicalComponents'] for i in r['items']],[[30],[36],[22]])
   self.assertTrue(all(i['guiMargin']>=.72 and i['faces']==i['cuboids']*6 and i['catalogApprovalState']=='agent_reviewed' for i in r['items']))
   self.assertFalse(r['runtimeChanged']);self.assertFalse(r['mountAuthorized']);self.assertFalse(r['nativeClientObserved']);self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
   for p in a.rglob('inventory.png'):
    im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(32,32));self.assertTrue(all(im.getpixel((x,y))[3]==0 for x in range(32) for y in range(32) if x in (0,31) or y in (0,31)))
 def test_signed_art_concepts_retained(self):
  src=json.loads((HERE/'manual.json').read_text())['studies']
  self.assertEqual(len([p for p in src[1]['parts'] if p[2]=='rib']),6) # two contiguous segments per each of three signed radial ribs
  self.assertEqual(len([p for p in src[1]['parts'] if p[1]=='Wood and leather reverse']),15)
  loop=[p for p in src[0]['parts'] if p[1]=='Carry ring'];self.assertTrue(all(p[5]==0 for p in loop));self.assertEqual(len(loop),5)
if __name__=='__main__':unittest.main()
