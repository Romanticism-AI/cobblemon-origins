from pathlib import Path
import os,re,unittest
from hashlib import sha256
from gathering_profession_levels import *

class Levels(unittest.TestCase):
    def setUp(self):
        self.source=os.environ.get('ORIGINS_CURRENT_HARVEST_PACKS')
    def test_curve_cadence_and_bounds(self):
        self.assertEqual(len(CURVE),10)
        self.assertTrue(all(a<b for a,b in zip(CURVE,CURVE[1:])))
        self.assertEqual([3*1200*w/t for t,w in CADENCE.values()],[36.,36.,36.])
        for _,w in CADENCE.values():
            xp=0;seen={1}
            for _ in range(200):
                xp=min(CURVE[-1],xp+w)
                seen.add(max(i for i,v in enumerate(CURVE,1) if xp>=v))
            self.assertEqual(xp,720)
            self.assertEqual(seen,set(range(1,11)))
    def test_wrong_source_no_output(self):
        for lane in LANES:
            with self.assertRaises(ValueError):replace(b'not a pack',lane)
    def test_compiled_current_success_and_exact_unchanged_source(self):
        if not self.source:self.skipTest('exact current source packs required')
        for lane in LANES:
            raw=(Path(self.source)/lane.filename).read_bytes()
            old=fenced(raw);result=replace(raw,lane);new=fenced(result)
            prefix=f'data/origins_canonical_{lane.provider}/function/'
            xp=f'owpg_x{lane.realm}';lv=f'owpg_l{lane.realm}'
            changed={k for k in old if old[k]!=new[k]}
            final={k for k in old if k.startswith(prefix+lane.final+'/') and k.endswith('.mcfunction')}
            self.assertEqual(changed,final|{prefix+'load.mcfunction'})
            for key in final:
                hook=f'function origins_canonical_{lane.provider}:profession/award\n'.encode()
                self.assertEqual(new[key].count(hook),1)
                self.assertEqual(new[key].replace(hook,b''),old[key])
                self.assertGreater(new[key].index(hook),new[key].index(f'{lane.receipt} matches 1 run return run'.encode()))
            f=lambda name:new[prefix+'profession/'+name+'.mcfunction'].decode()
            self.assertIn(f'#armed owpg_g{lane.realm} 0',new[prefix+'load.mcfunction'].decode())
            self.assertIn(f'execute unless score @s {lane.receipt} matches 1 run return 0',f('award'))
            self.assertIn('Health:0.0f',f('award'))
            self.assertEqual(f('derive').count(f'scoreboard players set @s {lv} '),10)
            for i,threshold in enumerate(CURVE[1:],2):self.assertIn(f'{xp} matches {threshold}.. run scoreboard players set @s {lv} {i}',f('derive'))
            weight=CADENCE[lane.realm][1]
            self.assertIn(f'players add @s {xp} {weight}',f('add'))
            self.assertIn(f'players set @s {xp} 720',f('final'))
            self.assertIn(f'..{720-weight} run return run',f('award'))
            self.assertIn(f'{720-weight+1}..719 run return run',f('award'))
            for name in ('derive','award','add','final','announce'):
                self.assertNotRegex(f(name),r'\b(give|clear|item replace|owze_lvl|owrh_rank|owzp_xp)\b')
            self.assertEqual(replace(raw,lane),result)

if __name__=='__main__':unittest.main()
