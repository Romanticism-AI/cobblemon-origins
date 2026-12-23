import unittest,os,tempfile,json
from pathlib import Path
from zipfile import ZipFile
from build import build,EXPECTED
HERE=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_exact_pilot_sources_and_rebuild(self):
  sources=Path(os.environ['ORIGINS_SIGNATURE_SOURCES']);choices=HERE.parent/'stage33_signature_pack_review/choices.json';old=choices.read_bytes()
  with tempfile.TemporaryDirectory()as d:
   a,b=Path(d)/'a',Path(d)/'b';p=build(choices,sources,a);build(choices,sources,b);self.assertEqual((a/'Paid-Pilot-Inventory-OFF.zip').read_bytes(),(b/'Paid-Pilot-Inventory-OFF.zip').read_bytes());self.assertEqual(choices.read_bytes(),old);self.assertTrue(p['signatureReceiptPolicyUnchanged']);self.assertFalse(p['productionMounted'])
   with ZipFile(a/'Paid-Pilot-Inventory-OFF.zip')as z:self.assertEqual(set(z.namelist()),{'Proof.json'}|{'review-only/'+k+'.png'for k in EXPECTED})
if __name__=='__main__':unittest.main()
