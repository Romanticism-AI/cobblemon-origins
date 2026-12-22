from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,unittest
import build_review as r
class Review(unittest.TestCase):
 def test_exact_pixel_shapes_and_clipping(self):
  d=json.loads((r.HERE/'manual.json').read_text())
  self.assertEqual(len(d['studies']),15)
  for s in d['studies']:
   im=r.paint(s,d['palettes'][s['realm']]);self.assertEqual(im.size,(16,16))
   self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
   self.assertEqual(len(r.components(r.points(im),True)),1)
   if s['slot']=='ring':
    t={(x,y) for x in range(16) for y in range(16)}-r.points(im);self.assertEqual(len(r.components(t,False)),2)
  s=d['studies'][0]
  with self.assertRaisesRegex(ValueError,'clipped'):r.paint(dict(s,runs=[[14,5,'ooo']]),d['palettes'][s['realm']])
 def test_bad_index(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad.json';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact native'):r.roster(p)
 @unittest.skipUnless(os.getenv('ORIGINS_STOCK_CLIENT') and os.getenv('ORIGINS_BASIC_INDEX'),'exact stock inputs needed')
 def test_inactive_exact_roster_and_deterministic_archive(self):
  c=Path(os.environ['ORIGINS_STOCK_CLIENT']);i=Path(os.environ['ORIGINS_BASIC_INDEX'])
  rows=r.roster(i);self.assertEqual(len(rows),15);self.assertEqual(len(r.metrics(rows)),18);self.assertEqual(len(r.tier2_metrics(rows)),15)
  with TemporaryDirectory() as t:
   t=Path(t);a=t/'a.zip';b=t/'b.zip';x=t/'a.png';y=t/'b.png'
   p=r.export(c,i,a,x);r.export(c,i,b,y)
   self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
   self.assertFalse(p['modelCodesAssigned']);self.assertFalse(p['mounted']);self.assertFalse(p['equippedModelAvailable'])
   with ZipFile(a) as z:
    self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),15);self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
