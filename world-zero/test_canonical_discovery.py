import unittest

from canonical_discovery import build, EXPECTED, N
from world_waypoints import attest, candidates, guide, home_routes


def fixture():
    tiers={}
    rows=[]
    for j,(i,(r,k)) in enumerate(EXPECTED.items()):
        w=dict(id=i,name=i.replace('_',' ').title(),realm=r,category=k,feet=[j,75,99],
               floor='tuff',steps_from_archive=50+j)
        if k=='dungeon':
            count=tiers.get(r,0);w['level']=[3,6,10][count];tiers[r]=count+1
        rows.append(w)
    return dict(native_minecraft_decode=True,region_readback_verified=True,complete_campaign_runtime=False,waypoints=rows)


class Discovery(unittest.TestCase):
    def test_fail_closed(self):
        receipt=fixture()
        build(receipt)
        for key in ('native_minecraft_decode','region_readback_verified','complete_campaign_runtime'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                build(dict(receipt,**{key:not receipt[key]}))
        receipt['waypoints'].append(receipt['waypoints'][0])
        with self.assertRaises(ValueError):build(receipt)

    def test_gates_and_footprint_before_seen(self):
        files=build(fixture())
        def get(name):return files[f'data/{N}/function/{name}.mcfunction']
        self.assertIn('set #armed owdsc_gate 0',get('load'))
        self.assertIn('score #armed owca_gate matches 1',get('tick'))
        self.assertIn('gamemode=adventure',get('pulse'))
        self.assertIn('if dimension minecraft:overworld',get('pulse'))
        self.assertEqual(len(get('scan').splitlines()),21)
        self.assertEqual(get('scan').count('nbt={OnGround:1b}'),21)
        for i in EXPECTED:
            self.assertIn(f'tag=!owdsc.{i}',get('scan'))
            self.assertIn(f'if function {N}:check/{i} run return run',get('scan'))
            self.assertIn('minecraft:tuff',get(f'check/{i}'))
            self.assertLess(get(f'found/{i}').index('if entity'),get(f'found/{i}').index('tag @s add'))
        self.assertFalse(any(bad in ''.join(files.values()) for bad in
                             ('giving','experience add','summon ','loot give','teleport ','spawnpoint','forceload')))

    def test_guide_and_dry_checks(self):
        one=fixture()['waypoints'][0]
        x,y,z=one['feet']
        with self.assertRaises(ValueError):attest([one],{(x,y,z):'stone'},[])
        w=attest([one],{(x,y-1,z):'stone'},[{'feet':one['feet'],'approach_steps':96}])[0]
        self.assertEqual((w['floor'],w['steps_from_archive']),('stone',96))
        self.assertIn('96 pasos',guide([w]))
        self.assertIn('no destinos de teletransporte',guide([w]))
        with self.assertRaises(ValueError):candidates({'stillwing':(0,70,0),'stormlee':(1,70,0),'emberwell':(2,70,0)},
                                                      fields={'Clinker Lee':[(0,70,0)]})

    def test_expedition_reconnaissance_tracks_own_real_ledger(self):
        default=build(fixture())
        enabled=build(fixture(),private_survey_brief=True)
        for realm,n in (('articuno',1),('zapdos',2),('moltres',3)):
            key=f'data/{N}/function/brief/progression/{realm}.mcfunction'
            brief=f'data/{N}/function/brief/{realm}.mcfunction'
            self.assertNotIn(key,default)
            self.assertIn(f'function {N}:brief/progression/{realm}',enabled[brief])
            for required in (f'owz_realm matches {n}',f'owpa_home matches {n}',f'owxw_r{n} matches 4',
                             'owxw_xp_step matches 3','owsuv_gate matches 1','owzp_lv matches 3..9',
                             'owsuv_step matches 7','owzp_lv matches 10','Dungeon victories are tracked separately',
                             f'/trigger owdsc_journal set 3'):
                self.assertIn(required,enabled[key])
            self.assertNotRegex(enabled[key],r'(?m)\b(?:scoreboard players (?:set|add|operation)|give|summon|advancement grant)\b')
            guide=enabled[key]
            self.assertLess(guide.index('owsuv_gate matches 1'),guide.index('owsuv_step matches 7'))
            self.assertLess(guide.index('owsuv_step matches 7'),guide.index('owdsc_journal set 3'))

    def test_brief_checks_real_gates_and_does_not_grant_authority(self):
        files=build(fixture())
        def get(name):return files[f'data/{N}/function/{name}.mcfunction']
        for realm,code in (('articuno',1),('zapdos',2),('moltres',3)):
            brief=get('brief/'+realm)
            self.assertIn(f'owz_realm matches {code}',brief)
            self.assertIn(f'unless score @s owxw_r{code} matches 4',brief)
            self.assertIn('owzp_lv matches 6..',brief)
            self.assertIn('owzp_lv matches 10..',brief)
            journal=next(l for l in brief.splitlines() if 'Dungeon Route Journal' in l)
            for proof in ('#journal ocs_ctl matches 1','#armed ocs_ctl matches 1',
                          '#geometry ocs_ctl matches 1','#armed owpa_gate matches 1',
                          'owpa_home = @s owz_realm','owz_entry_safe matches ..0','/trigger ocs_journal set 1'):
                self.assertIn(proof,journal)
            self.assertIn('owpa_gate matches 1',get('brief/class/'+realm))
            self.assertIn('owxt_gate matches 1',get('brief/tool/'+realm))
            self.assertIn('origins_canonical_arrival:pad/'+realm,get('brief/tool/'+realm))
            self.assertIn('/trigger owxt_tool',get('brief/tool/'+realm))
            self.assertIn('/trigger owxw_contract',get('brief/service/'+realm))
            self.assertNotIn('scoreboard players set',brief)
            self.assertNotIn('grant',get('brief/tool/'+realm))
        self.assertIn('owdsc_journal matches 2 run function',get('player'))
        self.assertIn('tag=origins.reedglass_solo_clear',get('brief/zapdos'))
        self.assertNotIn('tag=origins.reedglass_solo_clear',get('brief/articuno'))
        self.assertIn('if entity @s[x=-1771.5,y=81,z=-1055.5,distance=..4]',get('brief/articuno'))
        self.assertIn('The cyan strip comes into view after the bend.',get('brief/articuno'))
        for realm in ('zapdos','moltres'):
            self.assertNotIn('East Inspection Return',get('brief/'+realm))
        self.assertNotIn('tag @s add origins.reedglass_solo_clear',''.join(files.values()))

    def test_entry_profile_is_explicit_and_rolls_back_its_own_gates(self):
        self.assertFalse(any('/entry/' in name for name in build(fixture())))
        self.assertFalse(any('origins_canonical_survey:guide' in data for data in build(fixture()).values()))
        files=build(fixture(),private_entry_profile=True,private_survey_brief=True)
        self.assertIn('origins_canonical_survey:guide', files[f'data/{N}/function/player.mcfunction'])
        self.assertIn('[Next survey checkpoint]',files[f'data/{N}/function/journal.mcfunction'])
        def get(n):return files[f'data/{N}/function/{n}.mcfunction']
        self.assertIn('set #phase owdsc_entry 0',get('load'))
        self.assertNotIn('operator/arm',get('load'))
        self.assertIn('if entity @a run return 0',get('entry/prepare'))
        self.assertIn('if entity @a run return 0',get('entry/stop'))
        self.assertEqual(get('entry/verify').count('origins_canonical_arrival:'),4)
        a=get('entry/arm')
        self.assertLess(a.index('entry/verify'),a.index('origins_canonical_arrival:operator/arm'))
        self.assertEqual(a.count('return run function origins_canonical_discovery:entry/rollback'),4)
        self.assertIn('ticket/release',get('entry/release'))
        reverse=get('entry/rollback')
        self.assertLess(reverse.index('origins_canonical_discovery:operator/disarm'),reverse.index('origins_canonical_arrival:operator/disarm'))
        self.assertIn('set #phase owdsc_entry 0',reverse)
        self.assertNotIn('forceload remove all',''.join(files.values()))
        self.assertNotIn('owxw_xp_gate',''.join(files.values()))

    def test_home_chapters_use_their_own_three_proofs(self):
        rows=[dict(realm='articuno',category='dungeon',name=str(l),level=l,feet=(l,65,0)) for l in (3,6,10)]
        distances={'articuno':{(3,65,0):100,(6,65,0):300,(10,65,0):500}}
        self.assertEqual(home_routes(rows,distances)['articuno'],{3:100,6:300,10:500})
        distances['articuno'][10,65,0]=150
        with self.assertRaisesRegex(ValueError,'Non-progressive'):
            home_routes(rows,distances)

if __name__=='__main__':unittest.main()
