import os
from pathlib import Path
import unittest
from canonical_repair_kit import build, inputs, KIT_STACK, KIT, PAIRS, SLOTS, TIMBER
from stillwing_economy import give

ROOT=os.environ.get('ORIGINS_CANONICAL_ROOT')


class RepairKitTests(unittest.TestCase):
    def test_disabled_default_no_recipes(self):
        self.assertEqual(build()['tick'],'return 0\n')
        self.assertEqual(set(build()),{'load','tick'})

    def test_reviewed_identity(self):
        expected=give('paper',423212,'kit:1b','Stillwing Repair Kit',',max_stack_size=1')
        self.assertEqual('give @s '+KIT_STACK+' 1',expected)
        for q in (1,2,3):
            self.assertIn(f'stillwing:{{timber:1b,quality:{q}}}',TIMBER[q])
            self.assertIn('custom_model_data=423211',TIMBER[q])

    @unittest.skipUnless(ROOT,'Need exact canonical pad receipts')
    def test_all_six_mixed_input_combinations_and_full_inventory(self):
        p=Path(ROOT); site=inputs(p/'landmarks',p/'neutral')[0]['articuno']
        f=build(site)
        craft=f['craft']
        self.assertLess(craft.index('owxk_pair matches 1..6'),craft.index('function origins_canonical_repair_kit:place/1'))
        self.assertLess(craft.index('owxk_slot matches 1..36'),craft.index('function origins_canonical_repair_kit:debit/1'))
        self.assertLess(craft.index('owxk_paid matches 2'),craft.index('Both Timber units were consumed'))
        for i,(a,b) in enumerate(PAIRS,1):
            charged=[s.rsplit(' ',1) for s in f['debit/'+str(i)].splitlines() if ' clear @s ' in s]
            self.assertEqual(sum(int(qty) for _,qty in charged),2)
            self.assertEqual({int(cmd.split('quality:')[1][0]) for cmd,_ in charged},{a,b})
        for i,slot in enumerate(SLOTS,1):
            self.assertIn(f'unless items entity @s {slot} *',f[f'place/{i}'])
            self.assertIn(f'item replace entity @s {slot} with {KIT_STACK} 1',f[f'place/{i}'])
            self.assertIn(f'unless items entity @s {slot} {KIT}',f[f'rollback/{i}'])
            self.assertIn(f'item replace entity @s {slot} with minecraft:air',f[f'rollback/{i}'])
            self.assertEqual(f[f'rollback/{i}'].count('quality:'),3)

    @unittest.skipUnless(ROOT,'Need exact canonical pad receipts')
    def test_scope_and_first_contract_preserved(self):
        p=Path(ROOT);site=inputs(p/'landmarks',p/'neutral')[0]['articuno'];f=build(site)
        self.assertIn('block -1176 115 -502',f['court'])
        self.assertIn('origins_canonical_arrival:pad/articuno',f['court'])
        self.assertIn('owz_realm=1',f['court'])
        self.assertIn('owxft_gate matches 1',f['court'])
        self.assertIn('owze.issued',f['court'])
        self.assertIn('origins_canonical_class:eligible/starter_slot_1',f['court'])
        self.assertIn('/trigger owxw_contract set 1',f['menu'])
        repair=f['repair']
        debit=repair.index('item modify entity @s weapon.offhand')
        for cond in ('owxw_r1 matches 4','items entity @s weapon.mainhand','items entity @s weapon.offhand','owze_dur matches 0..3'):
            self.assertLess(repair.index(cond),debit)
        self.assertGreater(repair.index('add @s owze_dur 9'),debit)
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:give|loot|summon|owzc_xp|owzp_xp|setblock)\b')

    @unittest.skipUnless(ROOT,'Need exact canonical pad receipts')
    def test_fresh_paid_requests_check_life_and_prior_court_presence(self):
        p=Path(ROOT);site=inputs(p/'landmarks',p/'neutral')[0]['articuno']
        f=build(site,fresh_private_requests=True)
        for guard in ('DeathTime:0s','Health:0.0f'):
            self.assertIn(guard,f['court'])
        self.assertIn('at @s if function origins_canonical_repair_kit:court run function origins_canonical_repair_kit:present',
                      f['tick'])
        self.assertLess(f['present'].index(':request'),f['present'].index('owxk_seen = #now'))
        request=f['request'].splitlines()
        self.assertTrue(request[0].startswith('execute unless score @s owxk_seen matches 0..'))
        self.assertIn('owxk_left = @s owxk_lastleft',request[1])
        self.assertIn('owxk_left minecraft.custom:minecraft.leave_game',f['load'])
        self.assertLess(f['present'].index(':request'),f['present'].index('owxk_lastleft = @s owxk_left'))
        self.assertEqual(request[3],'scoreboard players operation @s owxk_age -= @s owxk_seen')
        self.assertTrue(request[4].startswith('execute unless score @s owxk_age matches 0..1'))
        self.assertTrue(request[-1].endswith(':dispatch'))
        for qty in ('1..','..-1'):
            self.assertTrue(any(line==f'scoreboard players reset @a[scores={{owxk_input={qty}}}] owxk_input'
                                for line in f['tick'].splitlines()))
        for action in ('load','operator/arm','operator/disarm'):
            for objective in ('owxk_seen','owxk_input'):
                self.assertIn('scoreboard players reset * '+objective,f[action])
        historical=build(site)
        for content in ('dispatch','craft','repair','debit/1','debit/6','menu'):
            self.assertEqual(historical[content],f[content])


if __name__=='__main__':
    unittest.main()
