import hashlib
import json
import unittest

from fishing_probe import bind, build, read_catalog


class FishingProof(unittest.TestCase):
    def test_inactive_without_site(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertEqual(set(f),{'load','tick'})
        self.assertIn('add #probe owrfish_gate 0',f['load'])

    def test_bound_commands_gate_and_do_not_reward(self):
        f=build(((198,63,334),(198,65,335),'Psyduck'))
        self.assertIn('in minecraft:overworld if score #build owz_state matches 2 if score #probe owrfish_gate matches 1',f['tick'])
        self.assertIn('if block 198 63 334 minecraft:water',f['tick'])
        self.assertIn('minecraft:bubble_column_up',f['spot'])
        self.assertIn('execute on owner if entity @s[x=198.5,y=65,z=335.5',f['bobber'])
        self.assertIn('owz_realm=1',f['bobber'])
        self.assertIn('if items entity @s weapon.mainhand minecraft:fishing_rod',f['bobber'])
        self.assertIn('if score @s owrfish_hit matches 1 run kill @s',f['bobber'])
        self.assertIn('owrfish_cd 200',f['signal'])
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:give|loot|summon|spawnpokemon)\b')

    def test_exact_catalog_water_and_composition(self):
        g={'spawn':[1,2,1],'width':6,'depth':5,'base_y':0,'blocks':[],
           'terrain':[[[1,'gravel',None] for _ in range(6)] for _ in range(5)]}
        g['terrain'][3][3]=[0,'gravel',1]
        terrain=json.dumps(g).encode()
        c={'version':'0.22','registry':[{'id':'F005','species':'Psyduck','approval':'user_approved','types':['Water'],'realms':['Articuno']}]}
        catalog=json.dumps(c).encode()
        site={'schema':'origins.fishing-probe.v1','geometry_sha256':hashlib.sha256(terrain).hexdigest(),
              'catalog_sha256':hashlib.sha256(catalog).hexdigest(),'water':[3,1,3],'bank_feet':[3,2,2],
              'district':'test','compose_report':{'schema':'origins.world-zero.compose.v1','districts':[{
              'id':'test','status':'preview','realm':'articuno','origin':[32,-16],'size':[6,5],
              'sha256':hashlib.sha256(terrain).hexdigest()}]}}
        self.assertEqual(bind(site,terrain,catalog),((35,1,-13),(35,2,-14),'Psyduck'))
        site['water']=[2,1,2]
        with self.assertRaises(ValueError):bind(site,terrain,catalog)
        c['registry'][0]['approval']='pending'
        with self.assertRaises(ValueError):read_catalog(json.dumps(c).encode())


if __name__=='__main__':unittest.main()
