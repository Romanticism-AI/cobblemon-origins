from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
import json,os,unittest
from PIL import Image
import build_review as b
class Review(unittest.TestCase):
 def test_bad_index(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact basic index'):b.export(Path(t)/'client',p,Path(t)/'out.zip',Path(t)/'out.png')
 @unittest.skipUnless(os.getenv('ORIGINS_STOCK_CLIENT'),'exact client')
 def test_exact_uv_and_negative(self):
  z,key,base,overlay,source,hashes=b.stock(Path(os.environ['ORIGINS_STOCK_CLIENT']))
  d=json.loads((b.HERE/'manual.json').read_text());s=d['patterns'][0]
  from copy import deepcopy
  broken=deepcopy(s);broken['motifs']['head']+=['11111111']*5
  with self.assertRaisesRegex(ValueError,'trim outside existing leather silhouette'):b.layer(broken,1,Image.alpha_composite(base[1],overlay[1]),key)
  for s in d['patterns']:
   for k in (1,2):
    im=b.layer(s,k,Image.alpha_composite(base[k],overlay[k]),key)
    self.assertEqual(im.size,(64,32));self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
  z.close()
 @unittest.skipUnless(os.getenv('ORIGINS_STOCK_CLIENT') and os.getenv('ORIGINS_BASIC_INDEX'),'exact stock inputs')
 def test_exact_scope_and_deterministic_review_pack(self):
  c=Path(os.environ['ORIGINS_STOCK_CLIENT']);i=Path(os.environ['ORIGINS_BASIC_INDEX'])
  with TemporaryDirectory() as t:
   t=Path(t);x=t/'x.zip';y=t/'y.zip';a=t/'a.png';d=t/'d.png'
   proof=b.export(c,i,x,a);b.export(c,i,y,d)
   self.assertEqual(x.read_bytes(),y.read_bytes());self.assertEqual(a.read_bytes(),d.read_bytes())
   self.assertEqual(len(proof['armorComponentProposals']),36);self.assertEqual(proof['originalPNGCount'],18);self.assertEqual(proof['registryPatternCount'],9)
   self.assertFalse(proof['registeredOrMounted']);self.assertFalse(proof['nativeClientObserved'])
   with ZipFile(x) as z:
    self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),18)
    self.assertTrue(all(n.startswith('OPTIONAL_RESOURCE_REVIEW/assets/origins_wear/textures/trims/models/armor/') for n in z.namelist() if n.endswith('.png')))
    self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
