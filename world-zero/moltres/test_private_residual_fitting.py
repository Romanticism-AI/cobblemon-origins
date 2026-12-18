import io
import itertools
import os
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

import private_residual_fitting as subject

class RecoveryTest(unittest.TestCase):
    def test_exhaustive_new_branch(self):
        # Interpret only this generated guarded transaction, not Vanilla or an arbitrary mcfunction.
        for q in (2,3):
            code=subject.branch(q).splitlines()
            pre=code[:9]
            self.assertEqual(pre[6],'execute unless score @s owrh_uses3 matches 1..2 run return 0')
            self.assertIn(subject.PICK,pre[7])
            self.assertIn(subject.fitting(q),pre[8])
            self.assertIn('tag=owxt.issued,tag=owrh.issued3',pre[3])
            self.assertIn('gamemode=adventure',pre[3])
            self.assertIn('owz_realm=3,owz_entry_safe=..0,owrh_id=1..,owrh_rank=1..',pre[3])
            self.assertIn('distance=..3',pre[3])
            self.assertIn('origins_canonical_class:eligible/starter_slot_1',pre[5])
            self.assertEqual(code[10:13],[
                'execute store success score @s owrp_ok run item modify entity @s weapon.offhand origins_professions:consume_one',
                'execute unless score @s owrp_ok matches 1 run return 0',
                'scoreboard players set @s owrh_uses3 12'])
            low,high=map(int,re.search(r'matches ([0-9]+)\.\.([0-9]+)',pre[6]).groups())
            final=int(code[12].split()[-1])
            for wear,grade,count,exact_tool,exact_item,debit_succeeds,profile in itertools.product(
                [None,*range(-1,14)],range(5),range(3),(False,True),(False,True),(False,True),
                itertools.product((False,True),repeat=6)):
                expected=all(profile) and wear in (1,2) and grade==q and count>0 and exact_tool and exact_item and debit_succeeds
                accepted=all((*profile,wear is not None and low<=wear<=high,exact_tool,
                    grade==q and count>0 and exact_item,debit_succeeds))
                after=(final,count-1) if accepted else (wear,count)
                self.assertEqual(after,(12,count-1) if expected else (wear,count))
                if expected:
                    self.assertLess(wear,3); self.assertIn(final-wear,(10,11))
                    self.assertFalse(low<=final<=high)  # same tick replay cannot burn remaining fitting
    def test_exact_package_delta(self):
        raw=Path(os.environ['ORIGINS_EXACT_WORKSHOP']).read_bytes()
        with ZipFile(io.BytesIO(raw)) as z:
            before={k:z.read(k) for k in z.namelist()}
        after=subject.build(raw)
        p=subject.PREFIX
        self.assertEqual(set(before)-set(after),set())
        self.assertEqual({k for k in before if before[k]!=after[k]},{
            p+'field/moltres.mcfunction',p+'use/cistern_fitting/2.mcfunction',p+'use/cistern_fitting/3.mcfunction'})
        self.assertEqual(set(after)-set(before),{p+'use/cistern_fitting/residual/2.mcfunction',
            p+'use/cistern_fitting/residual/3.mcfunction',subject.PROOF})
        self.assertIn(b'#moltres owrp_gate 0',after[p+'load.mcfunction'])
        for grade in (2,3):
            k=p+f'use/cistern_fitting/{grade}.mcfunction'
            added=[line for line in after[k].splitlines(keepends=True) if b'residual/' in line]
            self.assertEqual(len(added),1)
            self.assertEqual(after[k].replace(added[0],b''),before[k]) # original 0/premature uses untouched
        with self.assertRaises(ValueError): subject.build(raw+b'\0')

if __name__=='__main__': unittest.main()
