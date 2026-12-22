from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,unittest
import build as b
class Review(unittest.TestCase):
 def test_exact_java_editor_faces_and_connectivity(self):
  d=json.loads((b.HERE/'geometry.json').read_text());uu=set();n=0
  for s in d['models']:
   bb,j,t=b.build(s);self.assertEqual(bb['name'],s['label']);self.assertEqual(len(bb['elements']),len(j['elements']))
   self.assertEqual(bb['display'],j['display'])
   for x,y in zip(bb['elements'],j['elements']):
    self.assertEqual(x['from'],y['from']);self.assertEqual(x['to'],y['to']);self.assertEqual(x['origin'],y['rotation']['origin'])
    self.assertEqual(x['rotation'][2],y['rotation']['angle'])
    self.assertNotIn(x['uuid'],uu);uu.add(x['uuid']);n+=1
    for f in b.FACES:self.assertEqual(x['faces'][f]['uv'],[q*8 for q in y['faces'][f]['uv']])
   self.assertEqual(set(u for g in bb['outliner'] for u in g['children']),{x['uuid'] for x in bb['elements']})
  self.assertEqual(n,116)
 def test_damaged_geometry_and_bad_index(self):
  s=json.loads((b.HERE/'geometry.json').read_text())['models'][0]
  with self.assertRaisesRegex(ValueError,'coplanar'):b.validate(s['parts']+[['copy',*s['parts'][0][1:]]],b.PAL[s['realm']])
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact inactive'):b.export(p,Path(t)/'out')
 @unittest.skipUnless(os.getenv('ORIGINS_BASIC_INDEX'),'exact basic index required')
 def test_deterministic_inactive_review(self):
  with TemporaryDirectory() as t:
   a=Path(t)/'a';c=Path(t)/'b';i=Path(os.environ['ORIGINS_BASIC_INDEX'])
   p=b.export(i,a);q=b.export(i,c);self.assertEqual(p,q)
   for f in a.rglob('*'):
    if f.is_file():self.assertEqual(f.read_bytes(),(c/f.relative_to(a)).read_bytes())
   self.assertFalse(p['mounted']);self.assertFalse(p['customModelDataAssigned']);self.assertFalse(p['nativeClientVerified'])
if __name__=='__main__':unittest.main()
