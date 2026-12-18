import json
import unittest
import canonical_workshops as workshop
from canonical_arrival import REALMS


class ReserveTest(unittest.TestCase):
    def test_only_exact_candidate_changes_rivet_before_output(self):
        data=json.loads(workshop.recipes.BASE.read_bytes())
        courts={r:{'code':v[0],'anchor':v[4],'pad':[]} for r,v in REALMS.items()}
        original=workshop.build(data,courts)
        updated=workshop.build(data,courts,moltres_reserve=True)
        key='safety/moltres_reserve'
        self.assertNotIn(key,original)
        self.assertEqual({k for k in updated if original.get(k)!=updated[k]},
                         {'load',key,*(f'craft/blackglass_rivet/{q}' for q in (1,2,3))})
        for q in (1,2,3):
            name=f'craft/blackglass_rivet/{q}'
            extra=next(line for line in updated[name].splitlines() if key in line)
            self.assertEqual(updated[name].replace(extra+'\n',''),original[name])
            self.assertLess(updated[name].index(extra),updated[name].index('function origins_professions:space'))
            q1=updated['craft/cistern_fitting/1'].splitlines()
            self.assertNotIn('Practice Artisan','\n'.join(q1))
            self.assertEqual(sum('423243' in line and line.endswith(' 0') for line in q1),3)
            self.assertEqual(sum('423233' in line and line.endswith(' 0') for line in q1),3)
        with self.assertRaises(ValueError):
            workshop.build(dict(data, extra='not exact'),courts,moltres_reserve=True)

    def test_authentic_recovery_paths_and_no_writes(self):
        data=json.loads(workshop.recipes.BASE.read_bytes())
        court={r:{'code':v[0],'anchor':v[4],'pad':[]} for r,v in REALMS.items()}
        files=workshop.build(data,court,moltres_reserve=True)
        commands=files['safety/moltres_reserve'].splitlines()
        self.assertIn('execute unless score @s owrh_uses3 matches 0..12 run return 0',commands)
        self.assertEqual(len([x for x in commands if 'matches 3.. run return 1' in x]),1)
        queries=[x for x in commands if 'clear @s' in x]
        self.assertEqual(len(queries),7)
        self.assertTrue(all(x.endswith(' 0') for x in queries))
        for q in (1,2,3):
            self.assertEqual(sum(workshop.recipes.canonical_pred(data,'blackglass_copper',q) in x for x in queries),1)
            item=next(i for i,x in enumerate(commands) if workshop.recipes.canonical_pred(data,'cistern_fitting',q) in x)
            threshold=2 if q==1 else 0
            self.assertIn(f'owrh_uses3 matches 0..{threshold} run return 1',commands[item+1])
            use=files[f'use/cistern_fitting/{q}']
            self.assertIn(f'owrh_uses3 matches 0..{threshold}',use)
            self.assertIn('owrh.issued3',use)
        future=next(x for x in commands if 'matches 3..12' in x)
        for gate in ('owca_gate','owpa_gate','owxt_gate','owxb_gate'):
            self.assertIn(f'#armed {gate} matches 1',future)
        code='\n'.join(commands)
        self.assertIn('custom_model_data=423232',code)
        self.assertNotRegex(code,r'\b(give|loot|item modify)\b')

    def test_generated_readonly_state_matrix(self):
        import re
        d=json.loads(workshop.recipes.BASE.read_bytes())
        court={'moltres':{'code':3,'anchor':(0,0,0),'pad':[]}}
        code=workshop.build(d,court,moltres_reserve=True)['safety/moltres_reserve'].splitlines()

        def run(wear, copper=(), fittings=(), pick=True, issued=True, harvest=True, repair=True):
            selectors={}
            for grade in (1,2,3):
                for key,items in (('blackglass_copper',copper),('cistern_fitting',fittings)):
                    selectors[workshop.recipes.canonical_pred(d,key,grade)]=items.count(grade)
            mem={}
            for line in code:
                if line.startswith('execute unless entity'):
                    if not issued:return 1
                elif line.startswith('execute unless score @s owrh_uses3'):
                    if wear is None or not 0<=wear<=12:return 0
                elif line.startswith(('execute unless score #armed','execute unless score #moltres','execute unless function')):
                    if not repair:return 0
                elif m:=re.fullmatch(r'scoreboard players set @s (\w+) 0',line):
                    mem[m[1]]=0
                elif m:=re.fullmatch(r'execute store result score @s (\w+) run clear @s (.+) 0',line):
                    mem[m[1]]=int(pick) if '423232' in m[2] else selectors[m[2]]
                elif line.startswith('scoreboard players operation'):
                    mem['owrp_mreserve']+=mem['owrp_grade']
                elif 'matches 3.. run return 1' in line:
                    if mem['owrp_mreserve']>=3:return 1
                elif 'unless score @s owrp_mreserve matches 1..' in line:
                    if mem['owrp_mreserve']<1:return 0
                elif 'matches 3..12' in line:
                    if wear>=3 and harvest:return 1
                elif m:=re.search(r'owrh_uses3 matches 0\.\.(\d+) run return 1$',line):
                    if mem['owrp_mreserve']>=1 and wear<=int(m[1]):return 1
                elif line=='return 0':return 0
                else:self.fail(line)
            self.fail('no result')

        for wear in (0,1,2):
            self.assertFalse(run(wear,(1,3)))
            self.assertTrue(run(wear,(1,2,3)))
            self.assertFalse(run(wear,(1,2,-3))) # arbitrary/paper-looking inputs do not match
            self.assertTrue(run(wear,(1,3),(1,)))
            for grade in (2,3):
                self.assertEqual(run(wear,(1,3),(grade,)),wear==0)
        self.assertFalse(run(1,(2,3),(1,),pick=False))
        self.assertFalse(run(1,(1,2,3),pick=False))
        self.assertFalse(run(1,(2,3),(1,),repair=False))
        self.assertFalse(run(1,(1,2,3),repair=False))
        self.assertTrue(run(1,(2,3),(1,),harvest=False))
        self.assertFalse(run(1,(2,3),(-1,)))
        self.assertFalse(run(1,(2,3)))
        self.assertTrue(run(3,(2,3)))
        self.assertFalse(run(3,(2,3),harvest=False))
        for invalid in (None,-1,13):
            self.assertFalse(run(invalid,(1,2,3)))
        self.assertTrue(run(None,issued=False))


if __name__=='__main__':
    unittest.main()
