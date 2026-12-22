from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,unittest
from build import build,BASE,MANIFEST
PRE=('ORIGINS_SIGNATURE_INDEX','ORIGINS_STOCK_CLIENT','ORIGINS_SIGNATURE_SOURCES','ORIGINS_BASIC_V2')
@unittest.skipUnless(all(os.getenv(k) for k in PRE),'exact reconstructed inputs required')
class Review(unittest.TestCase):
 def test_deterministic_isolated_and_explicit_combined_preserves_bytes(self):
  i,c,s,b=(Path(os.environ[k])for k in PRE)
  with TemporaryDirectory() as td:
   p=Path(td);a=p/'a.zip';same=p/'same.zip';merged=p/'merged.zip';v=build(i,c,s,a);self.assertEqual(v,build(i,c,s,same));self.assertEqual(a.read_bytes(),same.read_bytes());m=build(i,c,s,merged,b);self.assertEqual(m['selectedCount'],97);self.assertEqual(m['baseBasicCount'],126);self.assertFalse(m['mounted']);self.assertFalse(m['nativeIssuance'])
   with ZipFile(a) as single,ZipFile(merged) as both,ZipFile(b) as original:
    for n in original.namelist():
     if n=='pack.mcmeta' or n.startswith(BASE):continue
     self.assertEqual(original.read(n),both.read(n),n)
    for n in single.namelist():
     if n in ('pack.mcmeta',MANIFEST) or n.startswith(BASE):continue
     self.assertEqual(single.read(n),both.read(n),n)
    old=json.loads(original.read('origins-basic-all-preview.json'));self.assertFalse(old['otherSignaturePackCoInstallAuthorized'])
    self.assertEqual(sum(x['selected'] for x in m['items']),97);self.assertEqual(sum(x['selected'] and x.get('untintedLeatherIcon',False) for x in m['items']),18)
    self.assertTrue(all(not x['approvedForIssue'] for x in m['items']))
   wrong=p/'bad';wrong.write_bytes(b'{}')
   with self.assertRaisesRegex(ValueError,'exact authority'):build(wrong,c,s,p/'bad.zip')
if __name__=='__main__':unittest.main()
