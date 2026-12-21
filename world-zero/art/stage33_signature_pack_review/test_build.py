import os,tempfile,unittest,json
from pathlib import Path
from hashlib import sha256
from build import build
from zipfile import ZipFile
from io import BytesIO
P=[Path(os.getenv(k,v)) for k,v in [('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'),('ORIGINS_STAGE33','/tmp/ORIGINS-Staged-Physical-33-OFF.zip'),('ORIGINS_CLIENT','/tmp/art-client.jar'),('ORIGINS_DROP_PACK','/tmp/ORIGINS-Stage33-All153-Drop-Art-Review.zip'),('ORIGINS_GEAR_SOURCES','/tmp/stage33-gear-source-final')]]
class SignatureReview(unittest.TestCase):
 def test_exact_pack_and_explicit_holds(self):
  b,r=build(*P);self.assertEqual((b,r),build(*P));self.assertEqual(sha256(b).hexdigest(),'5e5d49500d44b6abe4a1091b6c5e4b05bde6afd711eae2726b37fa5a893fba87')
  self.assertEqual(r['modeCounts'],{'model':42,'flat':55,'hold':5,'unallocated':4});self.assertEqual(r['familiesSelectedForReview'],89);self.assertEqual(r['familiesHeldWithoutSelector'],['F011'])
  self.assertEqual(len(r['auditedStage33Packs']),34);self.assertEqual(r['selectorCount'],194)
  self.assertTrue(all(not x['canEquip'] and not x['wornGeometryProved'] for x in r['items']))
  for x in r['items']:
   if x['mode'] in ('hold','unallocated'):self.assertFalse(x['selectedInOptionalArchive'])
  self.assertEqual({x['label'] for x in r['items'] if x['mode']=='unallocated'},{'Decoy Balloon','Crownfin Sword','Resonant Bell','Wraithsilk Mantle'})
  self.assertEqual({x['label'] for x in r['items'] if x['mode']=='hold'},{'Rift Ring','Starweaver Mace','Lunar Aegis','Nightwatch Longbow','Windward Mantle'})
  with ZipFile(BytesIO(b)) as z:self.assertTrue(all(n.startswith('assets/origins_signature_design/') for n in z.namelist() if n.endswith('.png')))
 def test_exact_input_pins_reject_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   for i in (0,1,3):
    p=Path(t)/str(i);p.write_bytes(P[i].read_bytes()+b' ');q=P.copy();q[i]=p
    with self.assertRaises(ValueError):build(*q)
if __name__=='__main__':unittest.main()
