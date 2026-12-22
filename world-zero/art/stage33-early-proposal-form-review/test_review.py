import json,os,unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
import build_review as e
class Review(unittest.TestCase):
    def test_exact_proposal_prior(self):
        old=e.old_rasters();self.assertEqual(set(old),set(e.EXPECTED))
        for im,r in old.values():
            self.assertEqual(r['origin'],'proposal_only')
            self.assertTrue(r['qualityHold'] and not r['visualApproval'])
            self.assertTrue(r['nameBasis'])
    def test_native_forms_and_mixed_overlap(self):
        old=e.old_rasters();data=json.loads((e.HERE/'manual.json').read_text())['studies']
        new={s['name']:e.paint(s) for s in data};rows=e.metrics(old,new)
        self.assertEqual(len(rows),21);self.assertEqual(sum(r['reduced'] for r in rows),20)
        held=next(r for r in rows if not r['reduced']);self.assertEqual({held['a'],held['b']},{'Soft Down','Currentbright Scale'})
        self.assertLess(sum(r['newMaximumShiftedJaccard'] for r in rows)/21,.66)
        for im in new.values():self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
        with self.assertRaisesRegex(ValueError,'clipped'):e.paint(dict(data[0],runs=[[14,5,'ooo']]))
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact official client required')
    def test_deterministic_original_only(self):
        c=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with TemporaryDirectory() as td:
            p=Path(td);a=p/'a.zip';b=p/'b.zip';x=p/'a.png';y=p/'b.png'
            proof=e.export(c,a,x);e.export(c,b,y)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertFalse(proof['newSelectorAllocated']);self.assertFalse(proof['priorPackModified'])
            self.assertTrue(all(r['proposalOnly'] for r in proof['items'].values()))
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{'Manual.json','Review-Only.json'}|{f'Sprites16/{r[0].split(":")[1]}.png' for r in e.EXPECTED.values()})
if __name__=='__main__':unittest.main()
