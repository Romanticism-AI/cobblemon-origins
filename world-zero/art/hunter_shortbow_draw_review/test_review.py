from pathlib import Path
from tempfile import TemporaryDirectory
import os,json,unittest
from export_review import export
from review_icons import export as icons
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II catalog')
class HunterShortbowReview(unittest.TestCase):
 def test_draw_geometry_and_scope(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'review';p=export(HERE/'manual.json',Path(os.environ['ORIGINS_ART_CATALOG']),out)
   self.assertEqual([i['connectedCuboids'] for i in p['items']],[21,29]);self.assertEqual([i['unchangedCuboids'] for i in p['items']],[18,26])
   self.assertEqual([i['faces'] for i in p['items']],[126,174]);self.assertFalse(p['mountAuthorized']);self.assertFalse(list(out.rglob('pack.mcmeta')))
 def test_icon_actual_distinction(self):
  with TemporaryDirectory() as t:
   p=icons(HERE/'icons32.json',Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'review')
   self.assertGreater(p['bowAlphaJaccard']['prior16'],.8);self.assertLess(p['bowAlphaJaccard']['newNearest16'],.4)
   self.assertFalse(p['nativeClientObserved']);self.assertTrue(all(i['visualHold'] for i in p['items']))
 def test_refuse_tampered_sources(self):
  for name,func,mutate in [('manual.json',export,lambda v:v.update(unbound=False)),('manual.json',export,lambda v:v['studies'][0]['parts'][0].__setitem__(5,0)),('icons32.json',icons,lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64))]:
   with TemporaryDirectory() as t:
    p=Path(t)/'source.json';v=json.loads((HERE/name).read_text());mutate(v);p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):func(p,Path(os.environ['ORIGINS_ART_CATALOG']),Path(t)/'review')
if __name__=='__main__':unittest.main()
