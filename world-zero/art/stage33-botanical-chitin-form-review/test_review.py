import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import export as e
class Review(unittest.TestCase):
    def test_exact_prior_held_sources(self):
        old=e.old_rasters();self.assertEqual(set(old),set(e.EXPECTED))
        self.assertTrue(all(r['qualityHold'] and not r['visualApproval'] for _,r in old.values()))
        self.assertEqual(old['Shear Serration'][1]['modelId'],641218)
    def test_native_mixed_shape_result(self):
        old=e.old_rasters();data=json.loads((e.HERE/'manual.json').read_text())['studies']
        new={s['name']:e.paint(s) for s in data};rows=e.compare_masks(old,new)
        self.assertEqual(len(rows),6);self.assertEqual(sum(r['reduced'] for r in rows),5)
        held=next(r for r in rows if not r['reduced']);self.assertEqual({held['a'],held['b']},{'Canopy Barb','Counterglow Wick'})
        for im in new.values():self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
        with self.assertRaisesRegex(ValueError,'clipped'):e.paint(dict(data[0],runs=[[15,1,'oooo']]))
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact official client needed')
    def test_deterministic_original_only(self):
        client=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with TemporaryDirectory() as td:
            p=Path(td);a=p/'a.zip';b=p/'b.zip';x=p/'a.png';y=p/'b.png'
            proof=e.export(client,a,x);e.export(client,b,y)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertTrue(proof['noNewSelector']);self.assertFalse(proof['existingPackModified'])
            self.assertIn('Retain prior',proof['items']['Counterglow Wick']['editorialDecision'])
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'Manual.json','Review-Only.json'}|{f'Sprites16/{r[0].split(":")[1]}.png' for r in e.EXPECTED.values()})
if __name__=='__main__':unittest.main()
