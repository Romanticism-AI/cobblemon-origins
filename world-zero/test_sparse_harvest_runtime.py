from pathlib import Path
import sys
import unittest

from sparse_harvest_runtime import audited, build, NODE

ROOT=Path(sys.argv.pop(1)) if len(sys.argv)>1 else None

class SparseRuntime(unittest.TestCase):
    def test_inactive_emits_no_runtime_actions(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertEqual(set(f),{'load','tick'})

    @unittest.skipIf(ROOT is None,'Exact private seam files required')
    def test_bound_stage_and_matching_tool_gates(self):
        f=build(audited(ROOT))
        for realm,job,num,tier,level in [('zapdos','lockbank_seam',2,1,3),('moltres','redwash_seam',3,2,6)]:
            self.assertIn(f'#{job} owzs_stage matches 2',f['tick'])
            self.assertIn(f'#{realm} owxg_gate matches 1',f['tick'])
            n=f['node/'+realm]
            self.assertIn(f'owz_realm={num}',n)
            self.assertIn(f'owzc_level={level}..,owxg_rank={tier}..',n)
            self.assertIn(f'origins_sparse:{{realm:{num},tier:{tier},mining_tool:1b}}',n)
            self.assertIn('distance=..0.79',n)
            self.assertIn('scoreboard players add @s owxg_swing 0',f['tick'])
            hit=f['hit/'+realm]
            self.assertLess(hit.index('has a claimant'),hit.index(f'add {NODE} owxg_hits 1'))
            self.assertIn(f'owxg_paid = {NODE} owxg_cycle',f['pay/'+realm])
            self.assertIn(f'owxg_owner = @s owxg_id',f['pay/'+realm])
            self.assertLess(f['pay/'+realm].index('store success'),f['pay/'+realm].index(f'operation {NODE} owxg_paid'))
        for target in ('1397 66 318 minecraft:clay','-1326 108 584 minecraft:calcite',
                        '1398 66 318 minecraft:andesite','-1325 108 584 minecraft:polished_tuff'):
            self.assertIn('if block '+target,f['tick'])
        self.assertIn('source:"lockbank_silt_clay",realm:2,tier:1,quality:3',f['pay/zapdos'])
        self.assertIn('source:"redwash_calcite",realm:3,tier:2,quality:3',f['pay/moltres'])
        self.assertTrue(f['tick'].endswith('run data remove entity @s attack\n'))
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:setblock|fill|xp|experience|loot)\b')

if __name__=='__main__':unittest.main()
