import os
from pathlib import Path
import unittest
from canonical_frostpine import BINDINGS, SLOTS, bind, build, walk

EVIDENCE=os.environ.get('ORIGINS_CANONICAL_ROOT')


class FrostpineTests(unittest.TestCase):
    def test_inactive_no_markers_or_ticks(self):
        self.assertEqual(build()['tick'],'return 0\n')
        self.assertEqual(set(build()),{'load','tick'})

    def test_no_unwalkable_geometry(self):
        self.assertEqual(walk({(0,1,0):'snow_block',(1,1,0):'tuff'},(0,2,0))[(1,2,0)],1)
        with self.assertRaises(ValueError):
            walk({(0,1,0):'stone',(0,3,0):'stone'},(0,2,0))

    @unittest.skipUnless(EVIDENCE,'Need exact canonical evidence')
    def test_exact_rooted_hosts_surface_and_clearance(self):
        sites=bind(Path(EVIDENCE))
        self.assertEqual(len(sites),3)
        self.assertEqual([r['host'] for r in sites],[b[3] for b in BINDINGS])
        f=build(sites)
        self.assertEqual(f['tick'].count('run summon minecraft:interaction'),3)
        self.assertIn('owxt_gate matches 1',f['tick'])
        self.assertNotIn('#build owz_state',f['tick'])
        for row in sites:
            k=row['id']
            self.assertEqual(f['shape/'+k].count('minecraft:stripped_spruce_log'),3)
            self.assertEqual(f['shape/'+k].count('minecraft:air'),3)
            self.assertGreater(row['woodland_dry_steps'],40)
            self.assertIn('owz_realm=1',f['node/'+k])
            self.assertIn('origins_canonical_class:eligible/starter_slot_1',f['node/'+k])
            self.assertIn('custom_model_data=423210',f['node/'+k])
            self.assertIn('data remove entity @s attack',f['node/'+k])
            self.assertIn('owxft_phase matches 0',f['node/'+k])
            self.assertIn('minecraft:happy_villager',f['node/'+k])
            self.assertIn('minecraft:smoke',f['node/'+k])

    @unittest.skipUnless(EVIDENCE,'Need exact canonical evidence')
    def test_claim_then_charge_and_finish_atom_order(self):
        f=build(bind(Path(EVIDENCE)))
        for name,*_ in BINDINGS:
            node=f['node/'+name];hit=f['hit/'+name];finish=f['finish/'+name]
            self.assertLess(node.index('owxft_lock <='),node.index('on attacker'))
            self.assertLess(hit.index('unless score #ft_'+name+' owxft_owner = @s owze_id'),hit.index('function origins_canonical_frostpine:wear'))
            self.assertIn('owxft_lock 100',hit)
            self.assertIn('owxft_due 600',finish)
            self.assertLess(finish.index('owxft_paid matches 1'),finish.index('owxft_due 600'))
            self.assertLess(finish.index('owxft_due 600'),finish.index('function origins_canonical_frostpine:wear'))
        self.assertEqual(f['wear'].count('remove @s owze_dur 1'),1)
        for q in (1,2,3):
            commands=f['deliver/'+str(q)].splitlines()
            self.assertEqual(len(commands),len(SLOTS))
            for slot,cmd in zip(SLOTS,commands):
                self.assertIn(f'unless items entity @s {slot} *',cmd)
                self.assertIn('owxft_paid matches 0',cmd)
                self.assertIn(f'with minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{q}}}}}',cmd)
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:give|setblock|fill|loot|experience|xp)\b')


if __name__=='__main__':
    unittest.main()
