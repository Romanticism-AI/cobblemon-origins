import copy
import json
import unittest

from profession_chains import BASE, CONSUME_ONE, build, compile_graph
from fishing_probe import build as fishing
from realm_harvest import build as harvest


class ProfessionTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(BASE.read_text())
        self.stations={'articuno':(188,76,490),'zapdos':(-893,88,873),'moltres':(1073,65,868)}

    def test_graph_dormant_and_no_loops_or_free_conversion(self):
        f=build(self.data)
        self.assertEqual(f['tick'],'return 0\n')
        for r in self.stations:
            self.assertIn(f'add #{r} owrp_gate 0',f['load'])
        bad=copy.deepcopy(self.data);bad['recipes'][0]['inputs']={'frostiron_brace':2}
        with self.assertRaises(ValueError):compile_graph(bad)
        bad=copy.deepcopy(self.data);bad['recipes'][0]['inputs']={'frostpine_timber':1}
        with self.assertRaises(ValueError):compile_graph(bad)

    def test_outputs_are_realm_matched_quality_conserving_use(self):
        f=build(self.data,self.stations)
        for key,value in f.items():
            if not key.startswith('craft/'):continue
            before,after=value.split('run give @s ',1)
            self.assertIn(' run clear @s ',before)
            self.assertIn('clear @s ',after)
            q=int(key[-1])
            self.assertIn(f'quality:{q}',before)
            self.assertIn(f'quality:{q}',after)
        self.assertIn('owzf.qualified',f['craft/frostiron_brace/1'])
        self.assertIn('owze_dur 8',f['use/frostiron_brace/3'])
        self.assertIn('owrh_uses3 10',f['use/cistern_fitting/1'])
        self.assertIn('minecraft:speed 5',f['use/reedlock_poultice/3'])
        self.assertNotIn('craft/meltwater_cake/1',f)
        for q in (2,3):
            self.assertIn('quality:1,gather:1b',f[f'sort/copper/{q}'])
            self.assertIn(f'gather:1b,quality:{q}',f[f'sort/copper/{q}'])
        self.assertLess(3*3,8+2*1)  # Three ore, three valid blows each; Q1 restores ten.
        h=harvest([('moltres',(0,70,0),[((11,75,0),(10,75,0))])])
        self.assertIn('owrh_uses3 matches 1..',h['hit/moltres'])
        self.assertIn('remove @s owrh_uses3 1',h['hit/moltres'])

    def test_landmark_workshop_and_per_profession_practice(self):
        f=build(self.data,self.stations)
        self.assertIn('x=188.5,y=76,z=490.5,distance=..3',f['player/articuno'])
        self.assertIn('owrp_input matches 1 run function origins_professions:menu/articuno',f['player/articuno'])
        self.assertIn('/trigger owrp_input set 12',f['menu/articuno'])
        self.assertIn('owrp_1_art matches 1..',f['craft/frostiron_brace/2'])
        self.assertIn('owrp_1_art matches 3..',f['craft/frostiron_brace/3'])
        self.assertIn('owrp_2_alch matches 3..',f['craft/reedlock_poultice/3'])
        self.assertNotIn('owrp_2_art matches',f['craft/reedlock_poultice/3'])
        craft=f['craft/stormfern_wrap/3']
        self.assertLess(craft.index('matches 3..'),craft.index('run give @s'))
        self.assertLess(craft.rindex('clear @s'),craft.rindex('add @s owrp_2_art 1'))
        for raw in ('frostpine_timber','frostiron_ingot','stormfern_fiber','copper'):
            self.assertIn('quality:1',f['sort/'+raw+'/3'])
            self.assertNotIn('add @s owrp_',f['sort/'+raw+'/3'])
        self.assertNotIn('craft/meltwater_cake/2', build(self.data,self.stations,cook_source=True))

    def test_crafted_field_kit_routes_and_exact_slot_consumption(self):
        f=build(self.data,self.stations)
        self.assertEqual(CONSUME_ONE,[{'function':'minecraft:set_count','count':-1,'add':True}])
        matrix=(('articuno','frostiron_brace',70,'owze.issued','owze_dur',8),
                ('zapdos','reedlock_poultice',80,None,None,None),
                ('moltres','cistern_fitting',90,'owrh.issued3','owrh_uses3',12))
        for realm,key,code,issued,wear,maximum_gain in matrix:
            self.assertIn('/trigger owrp_input set 8',f[f'menu/{realm}'])
            self.assertIn(f'function origins_professions:field/{realm}',f[f'player/{realm}'])
            self.assertIn('/trigger owrp_input set 8',f[f'craft/{key}/3'])
            self.assertIn(f'/trigger owrp_input set {code+3}',f[f'field/{realm}'])
            use=f[f'use/{key}/3']
            self.assertIn(f'quality:3}}}},custom_model_data={self.data["items"][key]["cmd"]}',use)
            self.assertNotIn('clear @s',use)
            debit=use.index('run item modify entity @s weapon.offhand')
            self.assertLess(use.index('items entity @s weapon.offhand'),debit)
            if wear:
                self.assertLess(use.index(f'tag={issued}'),debit)
                self.assertLess(use.index(f'{wear} matches 0..{12-maximum_gain}'),debit)
                self.assertGreater(use.index(f'add @s {wear} {maximum_gain}'),debit)
            else:
                self.assertLess(use.index('active_effects'),debit)
                self.assertGreater(use.index('effect give @s'),debit)
            for other,*_ in matrix:
                if other!=realm:
                    self.assertNotIn(key,f[f'player/{other}'])

    def test_legacy_bubbles_cannot_supply_the_future_cook_contract(self):
        site=((198,63,334),(198,65,335),'Psyduck')
        fish=fishing(site)
        self.assertNotRegex('\n'.join(fish.values()),r'\b(?:give|kill|loot|summon|owrfish_seen)\b')
        with self.assertRaisesRegex(ValueError,'cannot authorize'):
            fishing((*site,(198,65,340)))
        self.assertNotIn('craft/meltwater_cake/1',build(self.data,self.stations))
        f=build(self.data,self.stations,cook_source=True)
        self.assertIn('owrfish_seen matches 1',f['craft/meltwater_cake/1'])
        self.assertIn('river_pith',f['craft/meltwater_cake/1'])

if __name__=='__main__':unittest.main()
