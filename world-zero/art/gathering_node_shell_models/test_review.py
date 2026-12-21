from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest
from export_review import export
from contracts import contracts
HERE=Path(__file__).parent
class NodeShellReview(unittest.TestCase):
 def test_exact_host_contracts_and_source_only_geometry(self):
  c=contracts()
  self.assertEqual([p['workFace'] for p in c['blackglass_copper']['anchors']],['north','west','west'])
  self.assertEqual([p['workFace'] for p in c['frostpine_timber']['anchors']],['west','north','west'])
  self.assertEqual(c['frostiron_ore']['commercialWorkface'],'minecraft:terracotta')
  self.assertFalse(c['frostiron_ore']['commercialIssuerClaimed'])
  with TemporaryDirectory() as t:
    out=Path(t)/'review';p=export(HERE/'manual.json',out)
    self.assertEqual([[v['connectedCuboids'] for v in r['states']] for r in p['items']],[[5,3],[3,2]])
    self.assertTrue(all(r['states'][0]['localVisualBounds']['z'][1]>r['states'][1]['localVisualBounds']['z'][1] for r in p['items']))
    self.assertEqual(len(list(out.rglob('*.bbmodel'))),4);self.assertFalse(list(out.rglob('pack.mcmeta')))
    self.assertFalse(p['mountAuthorized']);self.assertFalse(p['collisionChanged']);self.assertFalse(p['activeSelectorAssigned'])
    self.assertFalse(p['placementOrOcclusionActuallyProved'])
 def test_wrong_source_refused(self):
  for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0]['states']['recovering'].update(south=['c'*16]*16)):
    with TemporaryDirectory() as t:
     p=Path(t)/'source';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
     with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
