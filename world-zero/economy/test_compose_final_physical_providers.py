"""Fail-before tests; real final artifact replay is a separate immutable fixture."""
import unittest
from unittest.mock import patch
from compose_final_physical_providers import build,scope_pack,bundle,flat,h
import json
class FinalPhysicalProviderTest(unittest.TestCase):
 def test_no_proofs_no_scope(self):
  with patch('compose_final_physical_providers.FINAL',None):
   with self.assertRaises(ValueError):build(b'bad',b'bad',{},b'bad',b'bad',b'bad',b'bad')
 def test_wrong_proof_before_archive(self):
  with patch('compose_final_physical_providers.FINAL',(h(b'exact'),)*5):
   with self.assertRaises(ValueError):build(b'changed',b'bad',{},b'exact',b'exact',b'exact',b'exact')
 def test_only_review_metadata_changes(self):
  f={'scope.json':b'{"active":false}','data/a/function/x.mcfunction':b'say TEST\n','data/a/tags/function/tick.json':b'{"values":["a:x"]}'}
  old=bundle(f);new=flat(scope_pack(old,'a','scope.json',{'geometry':'exact','authority':False}));self.assertEqual(new['data/a/function/x.mcfunction'],f['data/a/function/x.mcfunction']);self.assertEqual(new['data/a/tags/function/tick.json'],f['data/a/tags/function/tick.json']);m=json.loads(new['scope.json']);self.assertFalse(m['active']);self.assertFalse(m['authority']);self.assertEqual(m['scopePredecessorPack'],h(old))
  with self.assertRaises(ValueError):scope_pack(old,'a','data/a/tags/function/tick.json',{})
 def test_refuses_live_input(self):
  with self.assertRaises(ValueError):scope_pack(bundle({'scope.json':b'{"active":true}'}),'a','scope.json',{})
if __name__=='__main__':unittest.main()
