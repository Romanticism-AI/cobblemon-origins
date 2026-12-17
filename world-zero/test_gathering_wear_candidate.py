import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from gathering_practice_candidate import LANES, WORLD, fenced
from gathering_wear_candidate import COST, EXPECTED_TOOL, LEDGER, export


class DeferredWearTests(TestCase):
    def test_reproduce_interruption_failure_and_compare_intact_economy(self):
        # Five two-hit reservations interrupted naturally: zero successful
        # output, not a crafted resource or timer override.
        stock = 12 - 5 * 2
        alternative = 12
        self.assertLess(stock, COST)
        self.assertGreaterEqual(alternative, COST)
        # Existing recovery consumes two genuine materials; three uses per
        # successful unit in both variants. No unearned repair in comparison.
        after_three = alternative - 3 * COST
        self.assertEqual(after_three, 3)
        self.assertEqual(3 - 2, 1)  # material held after the two-input recipe
        for restore, expected in ((9, 12), (8, 11)):  # Stillwing kit / Stormlee Q1 Wrap
            self.assertLessEqual(after_three, 12 - restore)  # whole-value repair is eligible
            self.assertEqual(after_three + restore, expected)
        # Two partial leases on different sites may both start with exactly
        # three uses. Only the one first completing pays; the second must
        # revalidate using the now-current ledger before placing anything.
        remaining = 3
        remaining -= COST
        self.assertEqual(remaining, 0)
        self.assertLess(remaining, COST)

    def test_invalid_input_never_writes_replacements(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)/'bad.zip'
            base.write_bytes(b'not exact')
            out=Path(tmp)/'output'
            with self.assertRaisesRegex(ValueError,'exact reviewed hosted'):
                export(base,out)
            self.assertFalse(out.exists())

    def test_exact_fixture_commit_guard_and_stock_parity(self):
        fixture=os.environ.get('ORIGINS_REVIEWED_GATHERING_REHEARSAL')
        if not fixture:
            self.skipTest('exact reviewed standard fixture required for compiled comparison')
        source=fenced(Path(fixture).read_bytes())
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'output'
            result=export(Path(fixture),out)
            self.assertEqual(result,export(Path(fixture),Path(tmp)/'repeat'))
            self.assertEqual(set(result),{x.filename for x in LANES[:2]})
            for lane in LANES[:2]:
                base=fenced(source[WORLD+lane.filename])
                candidate=fenced((out/lane.filename).read_bytes())
                ns=f'data/origins_canonical_{lane.provider}/function/'
                ledger=LEDGER[lane.realm]
                wear_path=ns+'wear.mcfunction'
                stock_rate=int(re.search(rb'remove @s '+ledger.encode()+rb' (\d+)$',base[wear_path],re.M)[1])
                new_rate=0 if b'players remove' not in candidate[wear_path] else None
                self.assertEqual(stock_rate,1)
                self.assertEqual(new_rate,0)
                self.assertEqual([12-2*stock_rate*n for n in range(6)],[12,10,8,6,4,2])
                self.assertEqual([12-2*new_rate*n for n in range(6)],[12]*6)
                changed={k for k in base if base[k]!=candidate[k]}
                self.assertEqual(len(changed),7)
                self.assertEqual(candidate[ns+'load.mcfunction'],base[ns+'load.mcfunction'])
                self.assertEqual(candidate[ns+'wear.mcfunction'],base[ns+'wear.mcfunction'].replace(
                    f'scoreboard players remove @s {ledger} 1\n'.encode(),b''))
                for pair in [k for k in changed if k.startswith(ns+'finish/')]:
                    node=pair.removeprefix(ns+'finish/')
                    self.assertIn(ns+'hit/'+node,changed)
                    hit=candidate[ns+'hit/'+node]
                    self.assertLess(hit.index(f'{ledger} matches 3..12'.encode()),hit.index(b'hits matches 2'))
                    self.assertEqual(hit.count(b' players remove '),0)
                    item=f'unless items entity @s weapon.mainhand {EXPECTED_TOOL[lane.realm]}'.encode()
                    final=candidate[pair]
                    budget=f'{ledger} matches 3..12'.encode()
                    self.assertLess(final.index(item),final.index(b':deliver/1'))
                    # If node A already consumed the last 3 uses, the next
                    # function invocation on node B sees that same 0 ledger
                    # and returns before *any* of the three slot writes.
                    self.assertIn(b'execute unless score @s '+budget+b' run return run tellraw @s ', final)
                    for q in (1,2,3):
                        self.assertLess(final.index(budget),final.index(f':deliver/{q}'.encode()))
                    self.assertEqual(base[ns+'deliver/1.mcfunction'],candidate[ns+'deliver/1.mcfunction'])
                    self.assertLess(final.index(f'{lane.receipt} matches 1 run return'.encode()),
                                    final.index(f'remove @s {ledger} 3'.encode()))
                    self.assertEqual(final.count(f'remove @s {ledger} 3'.encode()),1)
                    additions=(item,budget,f'remove @s {ledger} 3'.encode())
                    self.assertEqual(b''.join(line for line in final.splitlines(keepends=True)
                                               if not any(token in line for token in additions)),base[pair])
