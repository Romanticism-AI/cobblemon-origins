import os
from io import BytesIO
from pathlib import Path
from unittest import TestCase,skipUnless
from zipfile import ZipFile
from private_rogue_sidestep_scratch import PREFIX, PICK, RESULT, emit, wrapped

ORIGINAL=os.getenv('ORIGINS_ROGUE_V2')

class Scratch(TestCase):
    def test_wrong_pack_rejected(self):
        with self.assertRaises(ValueError):emit(b'wrong pack')

    def test_all_early_inner_returns_still_unwind_cleanup(self):
        for name,entry in (('cast/left',True),('cast/right',True),('talent4/move/left',False),('talent4/move/right',False)):
            rows=wrapped(name,entry)
            nested=next(i for i,r in enumerate(rows) if 'store result' in r)
            clear=f'scoreboard players set @s {PICK} 0'
            if entry:self.assertEqual(rows[0],clear)
            self.assertEqual(rows[nested+1],clear)
            self.assertFalse(any('return' in line for line in rows[:nested+2]))
            self.assertIn('finish/success',rows[-2])
            self.assertIn('finish/failure',rows[-1])

    @skipUnless(ORIGINAL,'exact OFF V2 required')
    def test_stable_pack_only_adds_wrappers_and_replays_actual_logic(self):
        b=Path(ORIGINAL).read_bytes()
        self.assertEqual(emit(b),emit(b))
        path=lambda n:PREFIX+n+'.mcfunction'
        with ZipFile(BytesIO(b)) as prior,ZipFile(BytesIO(emit(b))) as v3:
            names=set(prior.namelist())
            diff={k for k in names if prior.read(k)!=v3.read(k)}
            wrappers={a+b for a in ('cast/','talent4/move/') for b in ('left','right')}
            self.assertEqual(diff,{'pack.mcmeta',*(path(k) for k in wrappers|{'operator/disarm','talent4/disarm','load'})})
            for name in wrappers:
                self.assertEqual(v3.read(path('talent4/guarded/'+name)),prior.read(path(name)))
            for name,value in [('success',1),('failure',0)]:
                self.assertEqual(v3.read(path('talent4/finish/'+name)).decode().splitlines(),
                                 [f'scoreboard players set @s {RESULT} 0',f'return {value}'])
            self.assertIn('scoreboard players set #armed owrs4_gate 0',v3.read(path('load')).decode())
            for name in ('operator/disarm','talent4/disarm'):
                self.assertIn(f'scoreboard players reset * {RESULT}',v3.read(path(name)).decode())
                self.assertNotIn('owzp_',v3.read(path(name)).decode())
