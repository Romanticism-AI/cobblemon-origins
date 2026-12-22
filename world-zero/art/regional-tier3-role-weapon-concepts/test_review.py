import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import build_review as r
class Review(unittest.TestCase):
 def test_literal_masks_and_negative_clipping(self):
  d=json.loads((r.HERE/'manual.json').read_text())
  self.assertEqual(len(d['studies']),15)
  for s in d['studies']:
   im=r.paint(s,d['palettes'][s['realm']])
   self.assertEqual(im.size,(16,16));self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
   self.assertEqual(len(r.components(r.points(im),True)),2 if s['role']=='Rogue' else 1)
  s=d['studies'][0]
  with self.assertRaisesRegex(ValueError,'clipped'):r.paint(dict(s,runs=[[14,5,'ooo']]),d['palettes'][s['realm']])
 def test_bad_index_refusal(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad.json';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'exact basic index'):r.roster(p)
 @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT') and os.environ.get('ORIGINS_BASIC_INDEX'),'exact stock inputs required')
 def test_exact_roster_archive_and_review_only(self):
  client=Path(os.environ['ORIGINS_STOCK_CLIENT']);index=Path(os.environ['ORIGINS_BASIC_INDEX'])
  rows=r.roster(index);self.assertEqual(len(rows),15);self.assertEqual(len(r.shape_metrics(rows)),15);self.assertEqual(len(r.tier2_metrics(rows)),15)
  with TemporaryDirectory() as t:
   t=Path(t);a=t/'a.zip';b=t/'b.zip';x=t/'a.png';y=t/'b.png'
   proof=r.export(client,index,a,x);r.export(client,index,b,y)
   self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
   self.assertFalse(proof['modelCodesAssigned']);self.assertFalse(proof['registeredOrMounted'])
   self.assertTrue(all(v['customModelData'] is None and not v['approvedForEquip'] for v in proof['items'].values()))
   with ZipFile(a) as z:
    self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),15);self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
