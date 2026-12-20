from pathlib import Path
import json
import os
import re
import unittest

from canonical_arrival import inputs, REALMS
import canonical_workshops as workshop


class CanonicalWorkshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if root:=os.environ.get('ORIGINS_EVIDENCE_ROOT'):
            p=Path(root)
            cls.courts,_=inputs(p/'landmarks',p/'neutral')
        else:
            cls.courts={r:{'code':t[0],'anchor':t[4],'pad':[(t[4][0],t[4][1]-1,t[4][2],'stone')]} for r,t in REALMS.items()}
        cls.files=workshop.build(json.loads(workshop.recipes.BASE.read_text()),cls.courts)

    def test_disarmed_and_no_legacy_mode(self):
        self.assertNotIn('#build owz_state',self.files['tick'])
        self.assertEqual(self.files['tick'].count('#armed owca_gate matches 1'),3)
        for realm in REALMS:
            self.assertIn(f'set #{realm} owrp_gate 0',self.files['load'])
            self.assertNotIn(f'set #{realm} owrp_gate 1',self.files['load'])
        self.assertIn('reset * owrp_input',self.files['load'])
        self.assertEqual(self.files['bridge/skinning'].strip(),'return 0')
        load=self.files['load'].splitlines()
        self.assertLess(load.index('scoreboard objectives add owrp_gate dummy'),
                        load.index('scoreboard players set #skinning owrp_gate 0'))
        self.assertNotIn('scoreboard players set #skinning owrp_gate 1',load)

    def test_per_realm_exact_court_support_and_craft_proximity(self):
        for realm,info in self.courts.items():
            x,y,z=info['anchor']
            self.assertIn(f'x={x+.5},y={y},z={z+.5},distance=..3',self.files['player/'+realm])
            for u,v,w,block in info['pad']:
                self.assertIn(f'block {u} {v} {w} minecraft:{block}',self.files['court/'+realm])

    def test_closed_stale_or_expired_requests_cannot_reenter_dispatch(self):
        tick=self.files['tick']
        self.assertIn('time query gametime',tick.splitlines()[0])
        self.assertEqual(tick.splitlines()[-2:],[
            'scoreboard players reset @a[scores={owrp_input=1..}] owrp_input',
            'scoreboard players reset @a[scores={owrp_input=..-1}] owrp_input',
        ])
        checks=self.files['request/fresh']
        self.assertIn('unless score @s owrp_seen matches 0..',checks)
        self.assertIn('owrp_age -= @s owrp_seen',checks)
        self.assertIn('unless score @s owrp_age matches 0..1',checks)
        self.assertNotRegex(checks,r'\b(give|clear|advancement)\b')
        for realm in REALMS:
            player=self.files['player/'+realm].splitlines()
            self.assertIn('function origins_professions:request/fresh',player[0])
            self.assertIn('scoreboard players operation @s owrp_seen = #now owrp_seen',player[-1])
        self.assertIn('reset * owrp_seen',self.files['load'])

    def test_scoped_workshop_voids_foreign_realm_and_changed_leave_count_before_dispatch(self):
        files=workshop.build(json.loads(workshop.recipes.BASE.read_text()),self.courts,scoped_requests=True)
        guard=files['request/fresh'].splitlines()
        checks=('owrp_wrealm = @s owz_realm','owrp_leaves = @s owrp_wleaves')
        for index,predicate in enumerate(checks):
            self.assertIn(predicate,guard[index])
            self.assertTrue(guard[index].endswith('run return run scoreboard players reset @s owrp_input'))
        self.assertIn('minecraft.custom:minecraft.leave_game',files['load'])
        self.assertEqual(guard[2:],self.files['request/fresh'].splitlines())
        for realm in REALMS:
            target=files['player/'+realm]
            self.assertTrue(target.startswith('scoreboard players add @s owrp_leaves 0\n'))
            self.assertLess(target.index('request/fresh'),target.index('owrp_wrealm = @s owz_realm'))
            self.assertLess(target.index('request/fresh'),target.index('owrp_wleaves = @s owrp_leaves'))
            self.assertEqual(target.splitlines()[1:-2],self.files['player/'+realm].splitlines())
        self.assertEqual({name for name in files if files[name]!=self.files[name]},
                         {'load','request/fresh',*(f'player/{realm}' for realm in REALMS)})
        def dispatch(realm,prior_realm,leaves,prior_leaves):
            scores={'owrp_wrealm':prior_realm,'owz_realm':realm,'owrp_leaves':leaves,'owrp_wleaves':prior_leaves}
            return all(scores[x.split()[4]]==scores[x.split()[7]] for x in guard[:2])
        self.assertTrue(dispatch(2,2,4,4))
        self.assertFalse(dispatch(3,2,4,4))
        self.assertFalse(dispatch(2,2,5,4))

    def test_optional_fitting_can_recover_one_use_without_minting_or_practice(self):
        data=json.loads(workshop.recipes.BASE.read_text())
        files=workshop.build(data,self.courts,moltres_fitting_regrade=True,scoped_requests=True)
        for q in (2,3):
            action=f'regrade/cistern_fitting/{q}'
            rows=files[action].splitlines()
            self.assertIn('if score @s owrp_input matches '+str(110+q),files['player/moltres'])
            self.assertNotIn(action,files['player/zapdos']+files['player/articuno'])
            self.assertIn('function origins_professions:court/moltres',rows[0])
            self.assertIn('custom_model_data=423232',rows[2])
            self.assertIn('owrh_uses3 matches 1 run return 0',rows[3])
            self.assertTrue(rows[5].endswith(workshop.recipes.canonical_pred(data,'cistern_fitting',q)))
            self.assertIn('owrp_regrade matches 1',rows[6])
            self.assertTrue(rows[7].endswith('with '+workshop.recipes.result(data,'cistern_fitting',1)+' 1'))
            self.assertEqual(sum('item replace ' in line for line in rows),1)
            self.assertNotRegex(' '.join(rows),r'\b(?:clear|give|loot|advancement|owrp_3_art)\b')
            self.assertEqual(files[f'use/cistern_fitting/{q}'],self.files[f'use/cistern_fitting/{q}'])
        self.assertNotIn('regrade/cistern_fitting/2',self.files)
        self.assertEqual(files['use/cistern_fitting/1'],self.files['use/cistern_fitting/1'])

    def test_craft_dispatch_requires_live_body_before_any_workshop_action(self):
        rows=self.files['tick'].splitlines()
        for realm,info in self.courts.items():
            code=info['code']
            expected=(f'execute if score #armed owca_gate matches 1 if score #{realm} owrp_gate matches 1 '
                      f'as @a[gamemode=adventure,nbt={{DeathTime:0s}},scores={{owz_realm={code},owz_entry_safe=..0}}] at @s '
                      f'unless entity @s[nbt={{Health:0.0f}}] if function origins_professions:court/{realm} '
                      f'run function origins_professions:player/{realm}')
            self.assertEqual([line for line in rows if line.endswith(f'player/{realm}')],[expected])
        # Even a previously unlocked trigger accepted on the lethal tick must
        # be discarded, not reach the keeper after the ordinary Respawn.
        self.assertEqual(rows[-2],'scoreboard players reset @a[scores={owrp_input=1..}] owrp_input')
        self.assertEqual(rows[-1],'scoreboard players reset @a[scores={owrp_input=..-1}] owrp_input')

    def test_canonical_sorting_never_normalizes_a_wrong_model_into_issued_stock(self):
        cases={'frostpine_timber':423211,'frostiron_ingot':423214,
               'stormfern_fiber':423231,'copper':423233}
        for name,model in cases.items():
            for grade in (2,3):
                lines=self.files[f'sort/{name}/{grade}'].splitlines()
                # Both the count and actual debit must require the same
                # full identity, not merely a matching custom-data tag.
                source=lines[0].split(' run clear @s ',1)[1].rsplit(' ',1)[0]
                self.assertIn(f'quality:{grade}',source)
                self.assertTrue(source.endswith(f',custom_model_data={model}]'))
                self.assertIn(f'clear @s {source} 1',lines)
                self.assertIn('matches 1.. run return 0',lines[1])
                self.assertIn(f'custom_model_data={model}',lines[3])

    def test_articuno_exact_grade_checks_model_at_count_and_debit(self):
        for grade in (1,2,3):
            lines=self.files[f'craft/frostiron_brace/{grade}'].splitlines()
            for model in (423211,423214):
                match=[x for x in lines if 'clear @s' in x and f'custom_model_data={model}' in x]
                self.assertEqual(len(match),2)
                self.assertTrue(all(f'quality:{grade}' in x for x in match))
                expected=match[0].split(' run clear @s ')[1].rsplit(' ',1)[0]
                self.assertEqual(match[1],f'clear @s {expected} 1')

    def test_field_repair_matches_issued_tool_before_any_payment(self):
        for key,model,wear in (('frostiron_brace',423210,'owze_dur'),
                               ('cistern_fitting',423232,'owrh_uses3')):
            for q in (1,2,3):
                lines=self.files[f'use/{key}/{q}'].splitlines()
                held=next(i for i,line in enumerate(lines) if 'weapon.mainhand' in line)
                debit=next(i for i,line in enumerate(lines) if 'run item modify entity' in line)
                credit=next(i for i,line in enumerate(lines) if f'players add @s {wear}' in line)
                self.assertIn(f',custom_model_data={model}] run return',lines[held])
                self.assertLess(held,debit)
                self.assertLess(debit,credit)
                self.assertIn('owrp_ok matches 1 run return 0',lines[debit+1])
        for q in (1,2,3):
            self.assertNotIn('weapon.mainhand',self.files[f'use/reedlock_poultice/{q}'])

    def test_field_menu_reuses_exact_eligibility_without_spending(self):
        for realm,key in (('articuno','frostiron_brace'),('zapdos','reedlock_poultice'),
                          ('moltres','cistern_fitting')):
            menu=self.files['field/'+realm]
            self.assertNotIn('clickEvent',menu)
            for grade in (1,2,3):
                preview=f'field/check/{key}/{grade}'
                offered=self.files[preview].splitlines()
                use=self.files[f'use/{key}/{grade}'].splitlines()
                preflight=use.index('scoreboard players set @s owrp_ok 0')
                self.assertEqual(offered[:-1],use[:preflight])
                self.assertEqual(sum('clickEvent' in line for line in offered),1)
                self.assertIn('clickEvent',offered[-1])
                self.assertNotRegex('\n'.join(offered),r'item modify|effect give|scoreboard players (set|add)|clear @s')
                self.assertTrue(all(' run return run tellraw' in line for line in offered[:-1]))
                route=next(line for line in menu.splitlines() if line.endswith(':'+preview))
                self.assertIn(f'quality:{grade}',route)
                self.assertIn('weapon.offhand',route)
                blocker='Current Speed' if realm=='zapdos' else 'matching tool'
                self.assertTrue(any(blocker.lower() in line.lower() for line in offered[:-1]))

    def test_uses_genuine_stock_and_no_xp(self):
        f=''.join(self.files.values())
        self.assertIn('origins_forge:',f)
        self.assertIn('origins_realm_harvest:',f)
        self.assertNotIn('owzc_xp',f)
        self.assertNotIn('owzp_xp',f)
        self.assertNotIn('summon ',f)


    def test_real_canonical_orders_keep_profession_threshold_and_input_cost(self):
        expected={'stormfern_wrap':('owrp_2_art',[423231]),
                  'reedlock_poultice':('owrp_2_alch',[423241,423231]),
                  'blackglass_rivet':('owrp_3_black',[423233]),
                  'cistern_fitting':('owrp_3_art',[423243,423233])}
        for recipe,(score,models) in expected.items():
            for grade in (1,2,3):
                code=self.files[f'craft/{recipe}/{grade}'].splitlines()
                probes=[x for x in code if 'clear @s' in x and x.endswith(' 0')]
                actual=[tuple(map(int,re.search(r'quality:(\d+).*custom_model_data=(\d+)',x).groups()))
                        for x in probes]
                self.assertEqual(actual,[(q,m) for m in models for q in range(grade,4)])
                if grade>1:
                    self.assertIn(f'{score} matches {1 if grade==2 else 3}..',code[0])
                award=code.index(f'scoreboard players add @s {score} 1')
                self.assertLess(max(i for i,x in enumerate(code) if 'owrp_due matches 0' in x),award)
                self.assertLess(max(i for i,x in enumerate(code) if x.endswith(' 0') and 'clear @s' in x),
                                next(i for i,x in enumerate(code) if 'run give @s' in x))
        self.assertNotIn('owrp_due',self.files['craft/frostiron_brace/1'])
        self.assertNotIn('owrp_due',self.files['sort/copper/2'])
        self.assertIn('Journeyman',self.files['menu/moltres'])

    def test_poultice_preserves_a_viable_owner_repair_before_debit(self):
        key='safety/stormfern_reserve'
        guard='execute unless function origins_professions:'+key
        for name,body in self.files.items():
            if name.startswith('craft/reedlock_poultice/'):
                self.assertLess(body.index(guard),body.index('run give @s'))
                self.assertLess(body.index(guard),body.index('owrp_due'))
                self.assertLess(body.index(guard),body.index('add @s owrp_2_alch'))
            else:
                self.assertNotIn(guard,body)
        commands=self.files[key].splitlines()
        denominator=int(re.search(r'set #cut_uses owrp_reserve (\d+)',self.files['load'])[1])
        self.assertEqual(denominator,3)
        def evaluate(uses,wrap,fiber,issued=True):
            # Evaluate the actual emitted scoreboard/query subset against
            # authentic stock only; no Minecraft client or inventory mutation.
            state={'owrh_uses2':uses, '#cut_uses':denominator}
            stock={423241:wrap,423231:fiber}
            for line in commands:
                if line.startswith('execute unless entity') and not issued:
                    return True
                if line.startswith('execute unless score @s owrh_uses2') and not 0<=uses<=12:
                    return True
                if m:=re.fullmatch(r'scoreboard players set @s (\w+) (-?\d+)',line):
                    state[m[1]]=int(m[2])
                if 'run clear' in line:
                    grade,model=map(int,re.search(r'quality:(\d).*custom_model_data=(\d+)\] 0$',line).groups())
                    state['owrp_grade']=stock[model].get(grade,0)
                if m:=re.fullmatch(r'scoreboard players operation @s (\w+) ([+/]?=) (@s|#cut_uses) (\w+)',line):
                    target,operator,holder,source=m.groups()
                    v=state['#cut_uses' if holder=='#cut_uses' else source]
                    state[target]=v if operator=='=' else state.get(target,0)+v if operator=='+=' else state[target]//v
                if m:=re.fullmatch(r'execute if score @s (\w+) matches (\d+)\.\. run return 1',line):
                    if state[m[1]]>=int(m[2]):return True
                if line=='return 0':return False
            self.fail('No explicit result from reserve guard')
        self.assertFalse(evaluate(3,{1:1},{1:1})) # unsafe exactly at first branch
        self.assertFalse(evaluate(5,{3:1},{3:1})) # premium grade still one unit
        self.assertTrue(evaluate(6,{1:1},{1:1})) # two possible complete cuts
        self.assertTrue(evaluate(3,{1:1},{1:1,2:1})) # one left plus one cut
        self.assertTrue(evaluate(0,{1:1},{1:1,3:2})) # 2 authentic Fiber remain
        self.assertTrue(evaluate(0,{1:1,3:1},{1:1})) # spare premium Wrap usable
        self.assertTrue(evaluate(0,{1:1},{1:1},issued=False)) # no local shears to strand

    def test_lowest_eligible_grade_then_progress_only_on_paid_orders(self):
        def simulate(supplies,free=True,practice=1):
            code=self.files['craft/blackglass_rivet/2'].splitlines()
            stock=dict(supplies);state={'owrp_3_black':practice};delivered=0
            def match(name,n):return state.get(name,0)>=int(n)
            for line in code:
                if line.startswith('execute unless function') and not free:
                    break
                rule=re.search(r'execute unless score @s (\w+) matches (\d+)(\.\.)? run return',line)
                if rule and not (match(rule[1],rule[2]) if rule[3] else state.get(rule[1],0)==int(rule[2])):
                    break
                if m:=re.fullmatch(r'scoreboard players (set|add) @s (\w+) (\d+)',line):
                    state[m[2]]=(state.get(m[2],0) if m[1]=='add' else 0)+int(m[3])
                if m:=re.fullmatch(r'scoreboard players operation @s (\w+) ([+-])= @s (\w+)',line):
                    state[m[1]]=state.get(m[1],0)+(1 if m[2]=='+' else -1)*state.get(m[3],0)
                if m:=re.search(r'clear @s .*quality:(\d+).*custom_model_data=(\d+)\] (0|1)$',line):
                    key=tuple(map(int,m.groups()[:2]))
                    if m[3]=='0':
                        state['owrp_grade']=stock.get(key,0)
                    elif state.get('owrp_due',0) and stock.get(key,0):
                        state['owrp_grade']=1
                        stock[key]-=1
                if 'run give @s' in line:
                    delivered+=1
                    state['owrp_ok']=1
            return stock,delivered,state['owrp_3_black']
        q1,q2,q3,impostor=(1,423233),(2,423233),(3,423233),(3,1)
        raw={q1:8,q2:1,q3:4,impostor:9}
        self.assertEqual(simulate(raw),({q1:8,q2:0,q3:3,impostor:9},1,2))
        self.assertEqual(simulate(raw,free=False),(raw,0,1))
        self.assertEqual(simulate(raw,practice=0),(raw,0,0))
        insufficient={q1:8,q2:1,impostor:9}
        self.assertEqual(simulate(insufficient),(insufficient,0,1))


if __name__=='__main__':
    unittest.main()
