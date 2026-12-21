import os,tempfile,unittest,json
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256
from build import build,BASE
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));REG=Path(os.getenv('ORIGINS_DROP_REGISTRY','/tmp/dec21-drop-registry.json'));STAGE=Path(os.getenv('ORIGINS_STAGE33_DROP_INDEX','/tmp/ORIGINS-Fifty-Drop-Capacity-Index.json'));OLD=Path(os.getenv('ORIGINS_SIGNED_DROP_PACK','/tmp/ORIGINS-Full-Signed-Drop-Art-Review.zip'))
class CompleteReview(unittest.TestCase):
 def test_exact_art_and_stage_index(self):
  raw,p=build(CAT,REG,STAGE,OLD);self.assertEqual((raw,p),build(CAT,REG,STAGE,OLD))
  self.assertEqual(len(p['items']),153);self.assertEqual(p['originCounts'],{'canonical':136,'proposal_only':17});self.assertEqual([p['native16Count'],p['native32Count']],[150,3])
  self.assertEqual({x['label'] for x in p['items'] if x['size']==32},{'Colored Feather','Chime Tongue','Rat Tail'})
  self.assertEqual(sha256(raw).hexdigest(),'b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137')
  self.assertEqual(sha256(OLD.read_bytes()).hexdigest(),BASE)
  self.assertEqual(sum(x['origin']=='canonical' for x in p['items']),136)
  with ZipFile(BytesIO(raw)) as z:
   self.assertTrue(all(n.startswith('assets/origins_drop/') for n in z.namelist() if n.endswith('.png')))
   self.assertEqual(len(z.namelist()),310)
  for k in ('artApproval','mountAuthorized','productionMounted','nativeClientObserved','nativeIssuance'):self.assertFalse(p[k])
 def test_four_pins_reject_mutations(self):
  pins=[CAT,REG,STAGE,OLD]
  with tempfile.TemporaryDirectory() as t:
   for i,path in enumerate(pins):
    p=Path(t)/str(i);p.write_bytes(path.read_bytes()+b' ')
    q=pins.copy();q[i]=p
    with self.assertRaises(ValueError):build(*q)
if __name__=='__main__':unittest.main()
