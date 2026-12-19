import os
from pathlib import Path
import unittest

from canonical_field_signs import NS, PADS, build, materialize, parser_fixture, retreat_route, RETREATS, verify
from canonical_tool_issue import build as issue_build
from canonical_arrival import REALMS


class TestFieldSigns(unittest.TestCase):
    def setUp(self):
        self.three=[dict(realm=realm,site='Test',species='cobblemon:'+species,behavior=behavior,
                         pads=[dict(feet=q,floor='stone',clue='fixture') for q in pads])
                    for realm,species,behavior,pads in zip(
                        ('articuno','zapdos','moltres'),('swinub','spearow','numel'),
                        ('defensive','aggressive','defensive'),PADS,strict=True)]
        self.files=build(self.three,enhanced=True)

    def function(self,field):
        return self.files[f'data/{NS}/function/{field}.mcfunction']

    def test_off_and_arm_continuous_canonical(self):
        self.assertIn('set #armed owfs_gate 0',self.function('load'))
        self.assertIn('reset * owfs_read',self.function('operator/disarm'))
        self.assertNotIn('set #armed owfs_gate 1',self.function('tick'))
        self.assertIn('owca_gate matches 1',self.function('operator/arm'))
        self.assertIn(f'function {NS}:operator/disarm',self.function('tick'))
        self.assertIn('dimension minecraft:overworld',self.function('world'))

    def test_only_admitted_local_clients_and_deliberate_read(self):
        self.assertNotIn('tag=owze.issued',self.function('dispatch'))
        self.assertNotIn('tag=owze.issued',self.function('tick'))
        bare_sites={key:dict(anchor=anchor,code=code,pad=[(anchor[0]+i,anchor[1]-1,anchor[2]+j,'stone')
                       for i in (-1,0,1) for j in (-1,0,1)])
                    for key,(code,_,_,_,anchor,_) in REALMS.items()}
        issue=issue_build(bare_sites)
        self.assertIn('Health:0.0f',self.function('dispatch'))
        for code,realm in enumerate(self.three,1):
            r=realm['realm']
            self.assertIn(f'function {NS}:{r}/admitted',self.function('dispatch'))
            who=self.function(r+'/admitted')
            rank='owze_lvl' if code==1 else 'owrh_rank'
            self.assertIn(f'scores={{owz_entry_safe=..0,owz_realm={code},{rank}=1..}}',who)
            self.assertIn(f'scoreboard players set @s {rank} 1',issue['init/'+r])
            self.assertIn('tag=owxt.issued',who)
            self.assertIn('Health:0.0f',who)
            local={'articuno':'owze.issued','zapdos':'owrh.issued2','moltres':'owrh.issued3'}[r]
            self.assertIn('tag='+local+',',who)
            self.assertIn('tag @s add '+local+'\n',issue['issue/'+r])
            self.assertIn('tag @s add owxt.issued\n',issue['issue/'+r])
            for foreign in {'owze.issued','owrh.issued2','owrh.issued3'}-{local}:
                self.assertNotIn('tag='+foreign+',',who)
            for i,pad in enumerate(realm['pads'],1):
                x,y,z=pad['feet']; prefix=f'{r}/sign_{i}'
                valid=self.function(prefix+'/valid')
                self.assertIn(f'loaded {x} {y} {z}',valid)
                self.assertIn(f'block {x} {y-1} {z} minecraft:stone',valid)
                self.assertIn(f'block {x} {y+2} {z} minecraft:air',valid)
                self.assertIn('distance=..1.15',valid)
                self.assertIn(f'owfs_hint matches {code*10+i} if score @s owfs_read matches 1 unless score @s owfs_cool matches 1..',self.function(prefix+'/ready'))
                reading=self.function(prefix+'/read')
                self.assertTrue(reading.startswith(f'execute unless function {NS}:{r}/admitted run return 0'))
                self.assertTrue(self.function(prefix+'/ready').startswith(f'execute unless function {NS}:{r}/admitted run return 0'))
                self.assertIn('set @s owfs_cool 120',reading)
                self.assertIn(f'positioned {x+.5} {y} {z+.5}',reading)
                self.assertIn(f'function {NS}:{r}/presence',reading)

    def test_clicks_bind_to_previous_grounded_sign_and_are_flushed_even_offline(self):
        tick=self.function('tick').splitlines()
        self.assertTrue(tick[-3].endswith('function '+NS+':dispatch'))
        self.assertEqual(tick[-2],'scoreboard players reset * owfs_read')
        self.assertTrue(tick[-1].endswith('function '+NS+':rearm'))
        for name,level,behavior in (('articuno',3,'Defensive'),('zapdos',2,'Aggressive'),('moltres',2,'Defensive')):
            ready=self.function(f'{name}/sign_1/ready')
            self.assertLess(ready.index('/read\n'),ready.index('scoreboard players set @s owfs_hint'))
            self.assertIn(f'Lv {level} scout · {behavior}',ready)
            self.assertIn('"value":"/trigger owfs_read set 1"',ready)
            self.assertIn('DeathTime:0s,OnGround:1b',self.function(f'{name}/admitted'))
            self.assertIn(f'function {NS}:{name}/sign_1/valid run return run scoreboard players enable @s owfs_read',self.function(f'rearm/{name}'))

    def test_strict_native_species_and_wild_not_fighting(self):
        for realm in self.three:
            text=self.function(realm['realm']+'/presence')
            self.assertIn('type=cobblemon:pokemon,distance=..12',text)
            self.assertIn(f'Species:"{realm["species"]}"',text)
            self.assertIn('if function '+NS+':eligible_specimen',text)
        strict=self.function('eligible_specimen')
        self.assertIn('BattleId run return 0',strict)
        self.assertIn(f'function {NS}:wild_living',strict)
        living=self.function('wild_living')
        for guard in ('PokemonOwnerId','Pokemon.PokemonOriginalTrainer','PokemonOriginalTrainerType:"NPC"',
                      'PokemonOriginalTrainerType:"PLAYER"','Health:0.0f','DeathTime:0s'):
            self.assertIn(guard,living)
        text=''.join(self.files.values())
        for avoid in ('spawnpokemon',' summon ',' damage ',' give ','experience ',' tag ','forceload add',
                      ' setblock ',' tp ','minecraft:player_hurt_entity','#build owz_state','owsz_stage'):
            self.assertNotIn(avoid,text)

    def test_field_read_distinguishes_engaged_wildlife_and_territory_advice(self):
        for info in self.three:
            realm=info['realm']
            read=self.function(f'{realm}/sign_1/read')
            query=self.function(f'{realm}/engaged')
            self.assertIn(f'Species:"{info["species"]}"',query)
            self.assertIn('distance=..12',query)
            self.assertIn(f'if function {NS}:wild_living if data entity @s BattleId',query)
            self.assertLess(read.index(f'{realm}/presence'),read.index(f'{realm}/engaged'))
            self.assertIn('owfs_seen matches 0 positioned',read)
            self.assertIn('owfs_seen matches 2 run tellraw',read)
            self.assertIn('owfs_seen matches 0 run tellraw',read)
            self.assertIn('Field advice:',read)
        self.assertIn('edge of the territory',self.function('zapdos/sign_1/read'))
        self.assertIn('do not strike first',self.function('articuno/sign_1/read'))
        compiled=parser_fixture(self.files)
        self.assertNotIn('type=cobblemon:pokemon',''.join(compiled.values()))

    def test_parser_fixture_is_separate_inert_and_preserves_native_source(self):
        fixture=parser_fixture(self.files)
        self.assertFalse(any(p.startswith('data/minecraft/tags/function/') for p in fixture))
        self.assertIn('DO NOT INSTALL',fixture['pack.mcmeta'])
        for realm in self.three:
            key=f'data/{NS}/function/{realm["realm"]}/presence.mcfunction'
            self.assertIn('type=cobblemon:pokemon',self.files[key])
            self.assertEqual(fixture[key],self.files[key].replace('type=cobblemon:pokemon','type=minecraft:husk'))

    def test_default_build_stays_baseline_without_enhanced_activation(self):
        default=build(self.three)
        for key,body in default.items():
            self.assertNotIn('/engaged',key)
            self.assertNotIn('/engaged',body)
            self.assertNotIn('Field advice:',body)
        self.assertEqual(len(parser_fixture(default)),len(default)-2)

    def test_duplicate_geometry_rejected(self):
        with self.assertRaisesRegex(ValueError,'overlapping habitat voxel'):
            materialize({'chunks':[{'cx':0,'cz':0,'columns':[[0,0,0,0,'stone'],[0,0,0,0,'stone']]}]})

    def test_retreat_step_needs_head_clearance_and_dry_support(self):
        block={(0,0,0):'tuff',(1,1,0):'polished_tuff',(2,1,0):'stone'}
        route=retreat_route(block,(0,1,0),(2,2,0))
        self.assertEqual(route['cells'],[(0,1,0),(1,2,0),(2,2,0)])
        self.assertIn((0,3,0,'air'),route['witnesses'])
        with self.assertRaisesRegex(ValueError,'not connected'):
            retreat_route(block|{(0,3,0):'stone'},(0,1,0),(2,2,0))
        with self.assertRaisesRegex(ValueError,'not connected'):
            retreat_route(block|{(1,2,0):'water'},(0,1,0),(2,2,0))

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_ROOT'),'exact canonical evidence not staged')
    def test_real_six_sites(self):
        p=Path(os.environ['ORIGINS_CANONICAL_ROOT'])
        catalog=Path(os.environ.get('ORIGINS_CANONICAL_CATALOG',p/'catalog.json'))
        sites,_=verify(catalog,p/'continent/Continental-Routes.json',p/'hunts')
        self.assertEqual(tuple(tuple(q['feet'] for q in s['pads']) for s in sites),PADS)
        self.assertEqual([s['species'] for s in sites],['cobblemon:swinub','cobblemon:spearow','cobblemon:numel'])
        self.assertTrue(all(len(s['job_sha256'])==64 for s in sites))
        self.assertTrue(all(q['floor']!='air' for s in sites for q in s['pads']))
        pack=build(sites)
        prefix=f'data/{NS}/function/'
        for site,selected in zip(sites,RETREATS,strict=True):
            for i,(pad,(_,landmark,destination)) in enumerate(zip(site['pads'],selected,strict=True),1):
                route=pad['route']
                self.assertEqual(route['cells'][0],pad['feet'])
                self.assertEqual(route['checkpoints'][-1],destination)
                self.assertEqual(route['steps'],len(route['cells'])-1)
                for a,b in zip(route['cells'],route['cells'][1:]):
                    self.assertEqual(abs(a[0]-b[0])+abs(a[2]-b[2]),1)
                    self.assertLessEqual(abs(a[1]-b[1]),1)
                sign=prefix+site['realm']+f'/sign_{i}/'
                self.assertIn('unless loaded',pack[sign+'route_valid.mcfunction'])
                self.assertEqual(pack[sign+'route_valid.mcfunction'].count('unless block'),len(route['witnesses']))
                self.assertIn('if function '+NS,pack[sign+'route.mcfunction'])
                self.assertIn(landmark,pack[sign+'route_show.mcfunction'])
                self.assertNotIn('route_valid',pack[prefix+'tick.mcfunction'])
        private=build(sites,enhanced=True)
        for site in sites:
            for i,pad in enumerate(site['pads'],1):
                x,y,z=pad['route']['cells'][1]
                self.assertIn(f' · {x} {y} {z}.',private[prefix+site['realm']+f'/sign_{i}/route_show.mcfunction'])
                route_hint=private[prefix+site['realm']+f'/sign_{i}/route_show.mcfunction']
                self.assertIn('First dry step from the sign:',route_hint)
                self.assertEqual('It does not lead to the road.' in route_hint,site['realm']=='moltres')



if __name__=='__main__':
    unittest.main()
