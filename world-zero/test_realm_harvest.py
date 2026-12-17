import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from realm_harvest import PROFILES, build, resolve


class RealmHarvest(unittest.TestCase):
    def test_default_bundle_is_inactive(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertTrue(all(not k.startswith(('install/','hit/','give/')) for k in f))
        for name in PROFILES:
            self.assertIn(f'scoreboard players add #{name} owrh_enabled 0',f['load'])
        self.assertNotIn('scoreboard players set #zapdos owrh_enabled 1','\n'.join(f.values()))

    def test_resolve_verified_translation_and_realm_separation(self):
        with TemporaryDirectory() as d:
            root=Path(d);dist=[];auth=[]
            for i,(realm,p) in enumerate(PROFILES.items()):
                name=realm+'.json'
                g=dict(width=32,depth=5,base_y=0,spawn=[2,2,2],
                       terrain=[[[1,'dirt',None] for _ in range(32)] for _ in range(5)],
                       sites={'counter':{'x':2,'feet_y':2,'z':2}},
                       blocks=[[25,2,2,p['host']]])
                raw=json.dumps(g).encode();(root/name).write_bytes(raw)
                dist.append(dict(id=realm,realm=realm,status='preview',origin=[256*i,-48],size=[32,5],
                                 geometry=name,sha256=hashlib.sha256(raw).hexdigest()))
                auth.append(dict(district=realm,service='counter',keeper=[2,2,2],nodes=[dict(host=[25,2,2],feet=[24,2,2])]))
            c={'schema':'origins.world-zero.compose.v1','districts':dist}
            a={'schema':'origins.realm-harvest.sites.v1','sites':auth}
            result=resolve(c,a,root);f=build(result)
            self.assertEqual(result[1][2][0][0],(281,2,-46))
            self.assertIn('score #zapdos owrh_enabled matches 1',f['tick'])
            self.assertIn('score #moltres owrh_enabled matches 1',f['tick'])
            self.assertIn('if block 281 2 -46 minecraft:copper_ore',f['validate/moltres'])
            self.assertIn('owz_realm=2',f['node/zapdos'])
            self.assertIn('owz_realm=3',f['node/moltres'])
            self.assertIn('minecraft:string[custom_model_data=423231',f['give/zapdos'])
            self.assertIn('minecraft:raw_copper[custom_model_data=423233',f['give/moltres'])
            self.assertNotIn('setblock','\n'.join(f.values()))
            self.assertLess(f['hit/zapdos'].index('current claimant'),f['hit/zapdos'].index('owrh_hits 1'))
            dist[1]['origin']=[0,-48]
            with self.assertRaises(ValueError):resolve(c,a,root)
            dist[1]['origin']=[256,-48]
            dist[0]['sha256']='bad'
            with self.assertRaises(ValueError):resolve(c,a,root)

if __name__=='__main__':unittest.main()
