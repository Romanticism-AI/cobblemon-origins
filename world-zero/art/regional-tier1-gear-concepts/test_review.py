import json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import build_review as r

class Review(unittest.TestCase):
    def test_exact_concept_grid_and_native_shapes(self):
        rows=r.roster();self.assertEqual(len(rows),15)
        self.assertEqual({s['worldRealm'] for s,_,_,_ in rows},{'articuno','zapdos','moltres'})
        self.assertEqual({s['role'] for s,_,_,_ in rows if s['slot']=='weapon'},{'Warrior','Hunter','Mage'})
        m=r.shape_metrics(rows);self.assertEqual(len(m),15)
        self.assertTrue(all(x['maximumShiftedJaccard']<1 for x in m))
        self.assertLess(max(x['maximumShiftedJaccard'] for x in m if x['slot']=='chest'),.82)
        for s,im,c4,c8 in rows:
            self.assertEqual(im.size,(16,16));self.assertEqual(sum(im.getchannel('A').histogram()[1:255]),0)
            if s['slot']=='feet':self.assertEqual(len(c4),2)
        s,_,_,_=rows[0];pal=json.loads((r.HERE/'manual.json').read_text())['palettes'][s['realm']]
        with self.assertRaisesRegex(ValueError,'clipped'):r.paint(dict(s,runs=[[14,5,'ooo']]),pal)
    def test_bad_index_refusal(self):
        with TemporaryDirectory() as t:
            p=Path(t)/'bad.json';p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'exact current'):r.index_witness(p,r.roster())
    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT') and os.environ.get('ORIGINS_BASIC_INDEX'),'exact client and root basic index needed')
    def test_exact_draft_table_and_original_only(self):
        client=Path(os.environ['ORIGINS_STOCK_CLIENT']);index=Path(os.environ['ORIGINS_BASIC_INDEX'])
        binding=r.index_witness(index,r.roster());self.assertEqual(len(binding),15)
        self.assertEqual(binding['origins_equipment:articuno/frostpine_runewood_staff']['roleMask'],8)
        self.assertEqual(binding['origins_equipment:zapdos/reedlock_reedbow']['roleMask'],4)
        self.assertEqual(binding['origins_equipment:moltres/ashford_headstone_mace']['roleMask'],1)
        with TemporaryDirectory() as t:
            p=Path(t);a=p/'a.zip';b=p/'b.zip';x=p/'a.png';y=p/'b.png'
            proof=r.export(client,index,a,x);r.export(client,index,b,y)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(x.read_bytes(),y.read_bytes())
            self.assertFalse(proof['modelCodesAssigned']);self.assertFalse(proof['registeredOrMounted'])
            self.assertTrue(all(row['customModelData'] is None and not row['approvedForEquip'] for row in proof['items'].values()))
            with ZipFile(a) as z:
                self.assertEqual(sum(n.endswith('.png') for n in z.namelist()),15)
                self.assertNotIn('pack.mcmeta',z.namelist())
if __name__=='__main__':unittest.main()
