from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,unittest
from build import export
@unittest.skipUnless(os.getenv('ORIGINS_BASIC_INDEX'),'exact canonical index required')
class Review(unittest.TestCase):
 def test_state_parity_and_exact_identity(self):
  with TemporaryDirectory() as td:
   root=Path(td)/'poses';j=export(Path(os.environ['ORIGINS_BASIC_INDEX']),root);seen=set();n=0
   self.assertEqual(len(j['models']),9);self.assertFalse(j['mounted']);self.assertFalse(j['carrierMigrationAuthorized']);self.assertFalse(j['selectorAssigned'])
   for identity,row in j['models'].items():
    self.assertEqual(row['carrier'],'minecraft:heart_of_the_sea');self.assertEqual(set(row['variants']),{'rest','half','full'});old=None
    for state,v in row['variants'].items():
     slug=identity.split('/')[1]+'_'+state;bb=json.loads((root/slug/(slug+'.bbmodel')).read_text());game=json.loads((root/slug/(slug+'.json')).read_text())
     self.assertEqual(bb['display'],game['display']);self.assertEqual(len(bb['elements']),len(game['elements']));self.assertTrue(bb['name'].startswith(row['label']))
     if old is None:old=bb['elements'][0]
     # exact immutable grip geometry across frames; no position-dislocation.
     self.assertEqual(bb['elements'][0]['from'],old['from']);self.assertEqual(bb['elements'][0]['to'],old['to'])
     for a,b in zip(bb['elements'],game['elements'],strict=True):
      self.assertNotIn(a['uuid'],seen);seen.add(a['uuid']);n+=1
      self.assertEqual(a['from'],b['from']);self.assertEqual(a['to'],b['to']);self.assertEqual(a['origin'],b['rotation']['origin']);self.assertEqual(a['rotation'][2],b['rotation']['angle'])
      for f,y in b['faces'].items():self.assertEqual(a['faces'][f]['uv'],[i*8 for i in y['uv']])
   self.assertGreater(n,400)
 def test_deterministic_and_refuse_wrong_identity(self):
  with TemporaryDirectory() as td:
   p=Path(td);a=p/'a';b=p/'b';bad=p/'bad';bad.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact canonical'):export(bad,p/'badout')
   self.assertEqual(export(Path(os.environ['ORIGINS_BASIC_INDEX']),a),export(Path(os.environ['ORIGINS_BASIC_INDEX']),b))
   for f in a.rglob('*'):
    if f.is_file():self.assertEqual(f.read_bytes(),(b/f.relative_to(a)).read_bytes())
if __name__=='__main__':unittest.main()
