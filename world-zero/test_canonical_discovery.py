import unittest

from canonical_discovery import build, EXPECTED, N
from world_waypoints import attest, candidates, guide, home_routes


def fixture():
    return dict(native_minecraft_decode=True,region_readback_verified=True,complete_campaign_runtime=False,
                waypoints=[dict(id=i,name=i.replace('_',' ').title(),realm=r,category=k,feet=[j,75,99],
                                floor='tuff',steps_from_archive=50+j)
                           for j,(i,(r,k)) in enumerate(EXPECTED.items())])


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

    def test_home_chapters_use_their_own_three_proofs(self):
        rows=[dict(realm='articuno',category='dungeon',name=str(l),level=l,feet=(l,65,0)) for l in (3,6,10)]
        distances={'articuno':{(3,65,0):100,(6,65,0):300,(10,65,0):500}}
        self.assertEqual(home_routes(rows,distances)['articuno'],{3:100,6:300,10:500})
        distances['articuno'][10,65,0]=150
        with self.assertRaisesRegex(ValueError,'Non-progressive'):
            home_routes(rows,distances)

if __name__=='__main__':unittest.main()
