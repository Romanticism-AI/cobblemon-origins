import os,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from export import export,HERE,SIX
CAT=Path(os.getenv('ORIGINS_ART_CATALOG','/tmp/art-stage-ii.json'));REG=Path(os.getenv('ORIGINS_DROP_REGISTRY','/tmp/dec21-drop-registry.json'));PIN='c62b7e0cfd151b1a79384803689612df596c6020df7f1826c6b0b044da357e28'
class ProposalDropVisualIndex(unittest.TestCase):
 def test_all_identity_sources_and_six_native32(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(CAT,REG,a);self.assertEqual(r,export(CAT,REG,b))
   self.assertEqual(r['totalUniqueIdentityCoverage'],153);self.assertEqual(r['signedCatalogNames'],136);self.assertEqual(r['existingProposalSpecificNames'],11);self.assertEqual(r['newProposalSpecificNames'],6)
   self.assertFalse(r['runtimeChanged']);self.assertFalse(r['mountAuthorized']);self.assertTrue(all(not i['activeSelectorAssigned'] and i['reviewOnly'] for i in r['items']))
   x=[i for i in r['items'] if i['grid']==[32,32]];self.assertEqual({(i['family'],i['label'],i['category']) for i in x},SIX)
   self.assertEqual(len(list(a.glob('*new32.png'))),6);self.assertEqual(len(list(a.glob('*prior16.png'))),6)
   self.assertTrue(all(i['priorGrid']==[16,16] and 'comparisonJudgment' in i for i in x))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
 def test_exact_registry_tamper_refused(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'altered.json';p.write_bytes(REG.read_bytes()+b' ')
   with self.assertRaisesRegex(ValueError,'exact candidate artifact'):export(CAT,p,Path(t)/'out')
if __name__=='__main__':unittest.main()
