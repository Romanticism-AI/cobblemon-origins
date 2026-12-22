from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest,json
from build import export,NS
@unittest.skipUnless(os.getenv('ORIGINS_SIGNATURE_INDEX') and os.getenv('ORIGINS_STOCK_CLIENT'),'exact immutable inputs required')
class Review(unittest.TestCase):
 def test_exact_pilots_and_no_mount(self):
  with TemporaryDirectory() as t:
   p=Path(t);c=Path(os.environ['ORIGINS_STOCK_CLIENT']);i=Path(os.environ['ORIGINS_SIGNATURE_INDEX']);a=p/'a.zip';b=p/'b.zip'
   j=export(c,i,a,p/'a.png');k=export(c,i,b,p/'b.png');self.assertEqual(j,k);self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual((p/'a.png').read_bytes(),(p/'b.png').read_bytes())
   self.assertFalse(j['mounted']);self.assertFalse(j['nativeIssuance']);self.assertTrue(j['leggingsNotProvided']);self.assertEqual(len(j['trimSources']),2)
   rows=j['armorComponentProposals'];self.assertTrue(rows['origins_signature:f028/trackplate_greaves']['historicalDetachedEligible']);self.assertFalse(rows['origins_signature:f033/riveted_oreguard']['historicalDetachedEligible']);self.assertTrue(all(not r['approvedForIssue'] for r in rows.values()))
   with ZipFile(a) as z:
    self.assertTrue(all('_leggings' not in n for n in z.namelist()));self.assertEqual(len([n for n in z.namelist() if '/trims/models/armor/' in n]),2)
    for n in z.namelist():
     if '/trim_pattern/' in n:self.assertEqual(json.loads(z.read(n))['template_item'],'minecraft:structure_void')
   wrong=p/'wrong';wrong.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact signature carrier'):export(c,wrong,p/'wrong.zip',p/'wrong.png')
if __name__=='__main__':unittest.main()
