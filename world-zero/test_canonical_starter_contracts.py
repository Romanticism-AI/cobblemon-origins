import os
from pathlib import Path
import unittest
from canonical_starter_contracts import build, bind, dry_steps, SCOPE


def fixture():
    return {realm:{'points':[(1000*r,70,500),(1000*r+20,70,500),(1000*r+40,70,500)],
                   'floors':['andesite','tuff','calcite'],'habitat':realm}
            for realm,(r,*_) in SCOPE.items()}


class ContractTests(unittest.TestCase):
    def test_off_and_no_gate_carryover(self):
        self.assertEqual(build()['tick'],'return 0\n')
        for r in SCOPE:
            self.assertIn(f'players set #{r} owxw_gate 0',build()['load'])

    def test_round_trip_gates_and_exact_one_offhand_spend(self):
        lines=build(fixture())
        all_lines='\n'.join(lines.values())
        self.assertNotRegex(all_lines,r'\b(?:kill|owzc_xp|owzc_level|give|summon|loot|setblock|clear)\b')
        for realm,(r,*_) in SCOPE.items():
            state=f'owxw_r{r}'
            self.assertIn(f'scores={{owz_realm={r}}}',lines['tick'])
            self.assertIn(f'#{realm} owxw_gate matches 1',lines['tick'])
            self.assertIn('if dimension minecraft:overworld',lines['tick'])
            player=lines['player/'+realm]
            for step,dest in enumerate(('start','mouth','field','finish')):
                line=next(s for s in player.splitlines() if s.endswith(f':{dest}/{realm}'))
                self.assertIn(f'{state} matches {step}',line)
                self.assertIn('if loaded ',line)
                self.assertIn(' minecraft:air ',line)
                action=lines[f'{dest}/{realm}']
                self.assertIn(f'players set @s {state} {step+1}',action)
            self.assertIn(f'{state} matches 1..3',next(s for s in player.splitlines() if s.endswith(f':cancel/{realm}')))
            finish=lines['finish/'+realm]
            change=finish.index('run item modify entity @s weapon.offhand')
            self.assertEqual(finish.count('item modify'),1)
            self.assertLess(finish.index('items entity @s weapon.mainhand'),change)
            self.assertLess(finish.index('items entity @s weapon.offhand'),change)
            self.assertLess(finish.index('tag='),change)
            self.assertLess(finish.index('Nothing consumed'),change)
            self.assertGreater(finish.index('owxw_debit matches 1'),change)
            self.assertGreater(finish.index(f'players set @s {state} 4'),change)
            self.assertNotIn('score #',finish)

    def test_quality_dispatch_and_full_wear_fit_before_debit(self):
        lines=build(fixture())
        for realm,model,part,uses in (
                ('zapdos',423241,'stormfern_wrap',(8,10,12)),
                ('moltres',423244,'cistern_fitting',(10,12,12))):
            finish=lines['finish/'+realm]
            for q,gain in enumerate(uses,1):
                line=next(s for s in finish.splitlines() if f'quality:{q}' in s)
                self.assertIn(f'key:"{part}",quality:{q}',line)
                self.assertIn(f'custom_model_data={model}',line)
                self.assertTrue(line.endswith(f'owxw_restore {gain}'))
            self.assertEqual(finish.count('quality:'),3)
            debit=finish.index('item modify')
            self.assertLess(finish.index('owxw_after += @s owxw_restore'),debit)
            self.assertLess(finish.index('owxw_after matches 0..12'),debit)
            wear=SCOPE[realm][-2]
            self.assertLess(debit,finish.index(f'operation @s {wear} = @s owxw_after'))
            self.assertLess(finish.index('owxw_restore 0'),finish.index('quality:1'))
        self.assertNotIn('quality:',lines['finish/articuno'])
        self.assertIn('fine:1b',lines['finish/articuno'])
        self.assertIn('owxw_restore 9',lines['finish/articuno'])

    def test_dry_walk_rejects_gap_and_clearance(self):
        terrain={(i,0,0):'polished_andesite' for i in range(5)}
        self.assertEqual(dry_steps(terrain,(0,1,0),(4,1,0)),4)
        del terrain[2,0,0]
        self.assertIsNone(dry_steps(terrain,(0,1,0),(4,1,0)))
        terrain[2,0,0]='stone'
        terrain[2,2,0]='stone'
        self.assertIsNone(dry_steps(terrain,(0,1,0),(4,1,0)))

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_ROOT'),'Need exact canonical evidence')
    def test_authored_court_approach_hunt_chain(self):
        rows=bind(Path(os.environ['ORIGINS_CANONICAL_ROOT']))
        self.assertEqual(set(rows),set(SCOPE))
        for site in rows.values():
            self.assertEqual(len(set(site['jobs'])),3)
            self.assertEqual(len(site['points']),3)
            self.assertTrue(all(n>=5 for n in site['dry_graph_steps']))
            self.assertTrue(site['geometry_sha256'])
            self.assertEqual(len(site['hunt_proof_sha256']),64)


if __name__=='__main__':
    unittest.main()
