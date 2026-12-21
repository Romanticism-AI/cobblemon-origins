from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest
from review import export,contracts
HERE=Path(__file__).parent
class ProfessionHand32SupplyReview(unittest.TestCase):
 def test_exact_recipe_scope_and_review_only(self):
  c=contracts();self.assertEqual(len(c),14);self.assertTrue(c['meltwater_cake']['dormantSource']);self.assertTrue(c['frostpine_binding']['dormantSource'])
  self.assertIsNone(c['meltwater_lantern_salve']['cmd']);self.assertTrue(c['rootweave_shears']['qualificationOnly'])
  self.assertTrue(c['frostiron_ingot']['trainingCustodyDistinct'])
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(HERE/'manual.json',out)
   self.assertEqual(sum('newHand32RGBA' in x for x in p['items']),12);self.assertEqual(sum('retainedExistingRGBA' in x for x in p['items']),2)
   self.assertFalse(p['runtimeChanged']);self.assertFalse(p['selectorAssigned']);self.assertFalse(p['mountAuthorized'])
   self.assertTrue(all(x['visualHold'] for x in p['items']))
   self.assertEqual(len(list(out.glob('*.png'))),15)
 def test_reject_wrong_source_and_binding(self):
  for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Other Brace'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
   with TemporaryDirectory() as t:
    p=Path(t)/'bad';v=json.loads((HERE/'manual.json').read_text());mutate(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):export(p,Path(t)/'out')
if __name__=='__main__':unittest.main()
