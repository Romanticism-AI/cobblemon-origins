from dataclasses import replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from stormlee_herbalist_tier2 import NS,Transaction,build,paper_transaction,survey_current


class Qualification(unittest.TestCase):
    def test_paper_cost_is_singleton_and_reserve_remains(self):
        s=Transaction(identity=91,stamped_identity=91,wear=0)
        p=paper_transaction(s)
        self.assertEqual((p.existing,p.offhand_count,p.offhand_grade,p.tool_owner_after),(2,0,0,91))
        self.assertEqual((p.wear,p.reserve_q1,p.original_shears),(0,1,True))
        self.assertEqual(paper_transaction(p),p)
        self.assertEqual(paper_transaction(replace(p,offhand_count=1,offhand_grade=2)).existing,2)
        self.assertEqual(paper_transaction(replace(p,tool_owner_after=0,offhand_count=1,offhand_grade=2)).tool_owner_after,0)

    def test_every_invalid_prerequisite_preserves_state(self):
        s=Transaction()
        for bad in (dict(armed=False),dict(eligible=False),dict(fresh=False),dict(identity=10),dict(identity=0),
            dict(stamped_identity=0),dict(paid_service=False),dict(artisan_crafts=2),dict(original_shears=False),
            dict(offhand_grade=1),dict(offhand_grade=3),dict(offhand_count=2),dict(offhand_count=0),
            dict(reserve_q1=0),dict(wear=-1),dict(wear=13),dict(already_has_trial_tool=True),dict(inline_swap_ok=False)):
            denied=replace(s,**bad)
            with self.subTest(bad=bad):self.assertEqual(paper_transaction(denied),denied)

    def test_exact_slot_commit_and_no_mutating_reserve(self):
        f=build({'benchPins':[(672,78,290,'minecraft:andesite')]})
        def fn(n):return f[f'data/{NS}/function/{n}.mcfunction']
        mutations=[lines for lines in f.values() if 'item replace entity' in lines]
        self.assertEqual(mutations,[fn('commit')])
        commit=fn('commit')
        self.assertEqual(commit.count('item replace entity'),1)
        self.assertIn('weapon.offhand with minecraft:shears[custom_model_data=423274',commit)
        self.assertIn('owner:$(owner)',commit)
        self.assertLess(commit.index(':stock'),commit.index('item replace entity'))
        self.assertLess(commit.index('owhb_result matches 1'),commit.index('owhb_rank 2'))
        self.assertIn('Inventory[{Slot:-106b,id:"minecraft:paper",count:1}]',fn('stock'))
        self.assertIn('quality:1',fn('stock'))
        self.assertIn('quality:2',fn('stock'))
        for key in ('original','grade','singleton','reserve'):
            self.assertTrue(fn('refuse/'+key).endswith('return 0\n'))
        self.assertIn('minecraft.custom:minecraft.leave_game',fn('load'))
        self.assertIn('owhb_session = @s owhb_audit',fn('fresh'))
        self.assertNotIn('reset * owhb_rank',fn('operator/disarm'))
        self.assertIn('owhb_owner = @s owrh_id',fn('held_tier2'))
        self.assertIn('owrh_uses2 matches 1..12',fn('held_tier2'))
        for content in f.values():
            for forbidden in ('give @','experience add','scoreboard players set @s owrh_rank',
                'scoreboard players set @s owrh_uses2','scoreboard players add @s owrh_uses2',
                'scoreboard players remove @s owrh_uses2','teleport ','summon ','setblock '):
                self.assertNotIn(forbidden,content)

    def test_fresh_survey_never_accepts_unreviewed_geometry(self):
        with TemporaryDirectory() as scratch:
            root=Path(scratch)
            bad=root/'arbitrary.zip'; bad.write_bytes(b'arbitrary geometry')
            with self.assertRaises(ValueError):
                survey_current(bad,root,bad)

    @unittest.skipUnless(all(os.environ.get(k) for k in ('ORIGINS_CURRENT_GEOMETRY','ORIGINS_CURRENT_WORKSHOPS','ORIGINS_EVIDENCE_ROOT')),
                         'Exact fresh geometry and stock Workshop required')
    def test_reviewed_current_survey_and_wrong_workshop(self):
        geometry,root,workshop=(Path(os.environ[k]) for k in
              ('ORIGINS_CURRENT_GEOMETRY','ORIGINS_EVIDENCE_ROOT','ORIGINS_CURRENT_WORKSHOPS'))
        proof=survey_current(geometry,root,workshop)
        self.assertEqual(proof['court'],(672,79,290))
        self.assertEqual(len(proof['benchPins']),9)
        self.assertTrue(proof['startsOff'])
        self.assertEqual(proof['source'],'current_canonical_baseline')
        self.assertFalse(proof['liveTested'])
        with TemporaryDirectory() as scratch:
            bad=Path(scratch)/'wrong.zip'
            raw=bytearray(workshop.read_bytes()); raw[-1]^=1
            bad.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,'Wrong current stock Workshop bytes'):
                survey_current(geometry,root,bad)


if __name__=='__main__':unittest.main()
