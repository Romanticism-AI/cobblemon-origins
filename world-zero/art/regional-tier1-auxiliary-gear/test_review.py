import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import build_review as r
class Review(unittest.TestCase):
    def test_literal_native_and_ring_holes(self):
        data=json.loads((r.HERE/'manual.json').read_text())
        self.assertEqual(len(data['studies']),15)
        for s in data['studies']:
            im=r.paint(s,data['palettes'][s['realm']])
            self.assertEqual(im.size,(16,16));self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
        s=data['studies'][0]
        with self.assertRaisesRegex(ValueError,'clipped'):r.paint(dict(s,runs=[[14,1,'ooo']]),data['palettes'][s['realm']])
    def test_wrong_index_refusal(self):
        with TemporaryDirectory() as t:
            p=Path(t)/'bad.json';p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'exact basic'):r.roster(p)
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT') and os.environ.get('ORIGINS_BASIC_INDEX'),'exact root identity index and client needed')
    def test_exact_draft_and_reproducibility(self):
        c=Path(os.environ['ORIGINS_STOCK_CLIENT']);i=Path(os.environ['ORIGINS_BASIC_INDEX'])
        rows=r.roster(i);self.assertEqual(len(rows),15)
        self.assertEqual(len(r.metrics(rows)),15)
        meters=r.offense_ring_metrics(rows);self.assertEqual(len(meters),3)
        self.assertTrue(all(x['maximumShiftedJaccard']<.80 for x in meters))
        with TemporaryDirectory() as td:
            p=Path(td);a=p/'a.zip';b=p/'b.zip';x=p/'a.png';y=p/'b.png'
            proof=r.export(c,i,a,x);r.export(c,i,b,y)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertFalse(proof['registeredOrMounted']);self.assertFalse(proof['modelCodesAssigned'])
            self.assertTrue(all(v['customModelData'] is None for v in proof['items'].values()))
            with ZipFile(a) as z:self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),15)
if __name__=='__main__':unittest.main()
