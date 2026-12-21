import json,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from export import export,HERE,corners,components,EXPECTED
PIN='c2334c248f9281a85beebbd286125db84153452561f586ceac4055d548ae33cf'
class ResourceVisualReview(unittest.TestCase):
 def test_exact_export_and_host_state_envelope(self):
  self.assertEqual(sha256((HERE/'manual.json').read_bytes()).hexdigest(),PIN)
  with tempfile.TemporaryDirectory() as t:
   a=Path(t)/'a';b=Path(t)/'b';r=export(a);self.assertEqual(r,export(b))
   self.assertEqual({i['key'] for i in r['items']},set(EXPECTED));self.assertEqual([[s['cuboids'] for s in i['states']] for i in r['items']],[[74,11],[24,6],[5,4]])
   for i in r['items']:
    for s in i['states']:
     self.assertEqual(s['faces'],s['cuboids']*6);self.assertTrue(all(0<=a<b<=16 for a,b in s['boundsXYZ']))
   for k in ('activeSelectorAssigned','collisionChanged','runtimeChanged','actualPlacementClaimed','actualOcclusionClaimed','nativeClientObserved'):self.assertFalse(r[k])
   self.assertFalse(any(a.rglob('pack.mcmeta')))
   for p in a.rglob('*'):
    if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
 def test_exact_anchor_context_and_physical_component_shapes(self):
  c=json.loads((HERE/'context.json').read_text())['items']
  self.assertEqual(c['stormfern']['host'],[943,71,570]);self.assertEqual(c['lockbank']['host'],[1397,66,318]);self.assertEqual(c['sootcap']['host'],[-1015,87,631])
  s=json.loads((HERE/'manual.json').read_text())['studies']
  self.assertEqual([len(components(x['states']['available'])) for x in s],[1,3,1])
  self.assertEqual([len(components(x['states']['recovering'])) for x in s],[1,3,1])
if __name__=='__main__':unittest.main()
