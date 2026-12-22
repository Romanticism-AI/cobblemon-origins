import json,os,unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
import build_review as e
class Review(unittest.TestCase):
    def test_exact_mixed_prior(self):
        old=e.old_rasters();self.assertEqual(set(old),set(e.EXPECTED))
        self.assertEqual({n for n,(im,r) in old.items() if im.width==32},{'Colored Feather','Rat Tail','Chime Tongue'})
        self.assertTrue(all(r['origin']=='proposal_only' and r['qualityHold'] for _,r in old.values()))
    def test_native_sizes_and_honest_mixed_result(self):
        old=e.old_rasters();data=json.loads((e.HERE/'manual.json').read_text())['studies']
        new={s['name']+'_'+str(s['size']):e.paint(s) for s in data}
        self.assertEqual(len(new),7)
        self.assertNotEqual(new['Psyduck Bill_16'].resize((32,32),e.Image.Resampling.NEAREST).tobytes(),new['Psyduck Bill_32'].tobytes())
        rows=e.metrics(old,new);self.assertEqual(len(rows),3);self.assertEqual(sum(r['reduced'] for r in rows),1)
        with self.assertRaisesRegex(ValueError,'conflate'):e.iou(old['Colored Feather'][0],new['Colored Feather_16'])
        with self.assertRaisesRegex(ValueError,'clipped'):e.paint(dict(data[0],runs=[[14,5,'ooo']]))
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact stock client required')
    def test_deterministic_original_only(self):
        c=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with TemporaryDirectory() as td:
            p=Path(td);a=[p/'a.zip',p/'a.png',p/'ab.png'];b=[p/'b.zip',p/'b.png',p/'bb.png']
            proof=e.export(c,*a);e.export(c,*b)
            for x,y in zip(a,b):self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertFalse(proof['newSelectorAllocated']);self.assertFalse(proof['priorPackModified'])
            self.assertTrue(all(r['priorRetained'] for r in proof['items'].values()))
            with ZipFile(a[0]) as z:self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),7)
if __name__=='__main__':unittest.main()
