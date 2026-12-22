import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from PIL import Image
from io import BytesIO
import build_review as e
class Review(unittest.TestCase):
    def test_exact_prior_identities_and_distinct_source_type(self):
        old=e.old_rasters();self.assertEqual(set(old),set(e.EXPECTED))
        for n in e.ALT_NAMES:
            self.assertEqual(old[n][1]['source'],'material_native_alternatives/manual.json')
        self.assertTrue(all(r['qualityHold'] and not r['visualApproval'] for _,r in old.values()))
    def test_manual_forms_and_mixed_metrics(self):
        old=e.old_rasters();data=json.loads((e.HERE/'manual.json').read_text())['studies']
        new={s['name']+'_'+str(s['size']):e.paint(s) for s in data}
        self.assertEqual(len(new),9)
        for n in ('Scentglass Lens','Fault Eyelet'):
            self.assertNotEqual(new[n+'_16'].resize((32,32),Image.Resampling.NEAREST).tobytes(),new[n+'_32'].tobytes())
        for im in new.values():self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
        rows=e.metrics(old,new);self.assertEqual(len(rows),21);self.assertEqual(sum(r['reduced'] for r in rows),12)
        with self.assertRaisesRegex(ValueError,'clipped'):e.paint(dict(data[0],runs=[[14,5,'ooo']]))
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact stock client required')
    def test_deterministic_original_only(self):
        c=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with TemporaryDirectory() as td:
            p=Path(td);a=[p/'a.zip',p/'a.png',p/'a32.png'];b=[p/'b.zip',p/'b.png',p/'b32.png']
            proof=e.export(c,*a);e.export(c,*b)
            for x,y in zip(a,b):self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertFalse(proof['newSelectorAllocated']);self.assertFalse(proof['priorPackModified'])
            self.assertIn('Retain previous',proof['items']['Cloudglass Needle']['decision'])
            with ZipFile(a[0]) as z:
                self.assertEqual(len(z.namelist()),11)
                self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),9)
                for n in z.namelist():
                    if n.endswith('.png'):
                        side=int(n.split('/')[0][7:]);self.assertEqual(Image.open(BytesIO(z.read(n))).size,(side,side))
if __name__=='__main__':unittest.main()
