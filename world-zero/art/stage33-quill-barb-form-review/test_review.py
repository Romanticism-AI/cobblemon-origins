import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
import export as e

class Review(unittest.TestCase):
    def test_exact_prior_held_sources(self):
        old=e.old_rasters();self.assertEqual(set(old),set(e.EXPECTED))
        self.assertTrue(all(r['qualityHold'] and not r['visualApproval'] for _,r in old.values()))
        self.assertEqual(old['Serrate Barb'][1]['modelId'],641238)
        self.assertEqual(old['Fork Quill'][1]['fallback'],641241)
    def test_shapes_structurally_distinct(self):
        old=e.old_rasters();s=json.loads((e.HERE/'manual.json').read_text())['studies'];new={x['name']:e.paint(x) for x in s}
        pairs=e.compare_masks(old,new);self.assertEqual(len(pairs),6)
        self.assertTrue(all(x['newMaximumShiftedJaccard']<x['oldMaximumShiftedJaccard'] for x in pairs))
        self.assertLess(sum(x['newMaximumShiftedJaccard'] for x in pairs)/6,.53)
        for im in new.values():self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
        with self.assertRaisesRegex(ValueError,'clipped'):e.paint(dict(s[0],runs=[[15,1,'oooo']]))
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact official client needed')
    def test_deterministic_original_only(self):
        c=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with TemporaryDirectory() as t:
            p=Path(t);a=p/'a.zip';b=p/'b.zip';x=p/'a.png';y=p/'b.png'
            proof=e.export(c,a,x);e.export(c,b,y)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertTrue(proof['noNewSelector']);self.assertFalse(proof['existingPackModified'])
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'Manual.json','Review-Only.json'}|{f'Sprites16/{r[0].split(":")[1]}.png' for r in e.EXPECTED.values()})
            with self.assertRaises(ValueError):e.export(c,a,x)

if __name__=='__main__':unittest.main()
