from io import BytesIO
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from forge_shelf_trial import bind,compile_pack,qualifies,FACES,RECEIPTS,STAND

FIELD=os.environ.get('ORIGINS_CIRQUE_FIELDS')
BASE=dict(armed=True,adventure=True,realm=1,level=6,service=4,survey=3,
          exact_forge=True,class_eligible=True,profile=7,work_ids={k:7 for k in RECEIPTS})


class ForgeShelf(unittest.TestCase):
    def test_real_progression_and_own_distinct_work(self):
        self.assertTrue(qualifies(**BASE))
        for key,value in dict(armed=False,adventure=False,realm=2,level=5,service=3,survey=2,
                              exact_forge=False,class_eligible=False,profile=0,work_ids={}).items():
            self.assertFalse(qualifies(**{**BASE,key:value}),key)
        for receipt in RECEIPTS:
            self.assertFalse(qualifies(**{**BASE,'work_ids':{**BASE['work_ids'],receipt:99}}))
            self.assertFalse(qualifies(**{**BASE,'work_ids':{k:7 for k in RECEIPTS if k!=receipt}}))
        self.assertFalse(qualifies(**{**BASE,'work_ids':{**BASE['work_ids'],'fourth':7}}))

    @unittest.skipUnless(FIELD,'exact canonical source required')
    def test_evidence_binds_three_pairs_and_guarded_commands(self):
        evidence=bind(Path(FIELD))
        added,floors,d=evidence
        self.assertEqual(len(added),7)
        self.assertEqual(len(floors),11)
        self.assertEqual(len(d),4)
        self.assertTrue(all(x>0 for x in d.values()))
        pack=compile_pack(evidence)
        with ZipFile(BytesIO(pack)) as z:
            files={k:z.read(k).decode() for k in z.namelist()}
        self.assertIn('data/minecraft/tags/function/tick.json',files)
        placement=next(v for k,v in files.items() if k.endswith('/operator/place.mcfunction'))
        self.assertEqual(7,placement.count(' keep'))
        self.assertLess(placement.index('if entity @a'),placement.index('setblock'))
        self.assertLess(placement.rindex('unless block'),placement.index('setblock'))
        checks=next(v for k,v in files.items() if k.endswith('/verified_work.mcfunction'))
        for key in RECEIPTS:
            self.assertIn(f'score @s {key} = @s owze_id',checks)
            self.assertFalse(any('players set @s '+key in v for v in files.values()))
            venue=key.removeprefix('owxmf_')
            read=next(v for k,v in files.items() if k.endswith('/work/read/'+venue+'.mcfunction'))
            hit=next(v for k,v in files.items() if k.endswith('/work/hit/'+venue+'.mcfunction'))
            award=next(v for k,v in files.items() if k.endswith('/work/receipt/'+venue+'.mcfunction'))
            self.assertIn('on attacker if function',read)
            self.assertIn('distance=..0.78',read)
            self.assertIn('unless items entity @s weapon.mainhand *',read)
            self.assertIn('owxmf_due <= #now',read)
            self.assertIn('unless score #'+venue+' owxmf_owner = @s owze_id',hit)
            self.assertIn('owxmf_hits matches 0..2',hit)
            self.assertIn('owxmf_at 5',hit)
            self.assertIn('owxmf_due 80',hit)
            self.assertIn('owxmf_hits matches 3',award)
            self.assertEqual(1,sum(f'operation @s {key} = @s owze_id' in v for v in files.values()))
            self.assertIn(f'if score @s {key} = @s owze_id run return 0',award)
        self.assertFalse(any('give @s' in v or 'owzf.qualified' in v or 'om_paid' in v for v in files.values()))


if __name__=='__main__':
    unittest.main()
