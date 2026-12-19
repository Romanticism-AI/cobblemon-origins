import hashlib
import json
from itertools import product
import re
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from forge_economy import build, placements, NODE


class ForgeTests(unittest.TestCase):
    def test_dormant_pack_has_no_entities_or_fabrication_routes(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertNotIn('summon',f['install'])
        self.assertFalse(any(k.startswith('smelt/') for k in f))

    def test_exact_voxel_and_dry_access_contract(self):
        with TemporaryDirectory() as tmp:
            file=Path(tmp)/'synthetic-not-playable.json'
            file.write_text(json.dumps({'voxels':[[4,10,8,'minecraft:iron_ore']],
                'reachable_feet':[[3,10,8],[2,10,8]]}))
            manifest={'schema':'origins-forge-layout/1','voxel_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
                'realms':[{'realm':'Articuno','level_band':[4,6],'forge_feet':[2,10,8],
                           'seams':[{'ore':[4,10,8],'feet':[3,10,8]}]}]}
            f=build(placements(manifest,file))
            self.assertIn('if block 4 10 8 minecraft:iron_ore',f['install'])
            self.assertIn('scores={owz_realm=1}',f['player'])
            self.assertNotIn('smelt/2/1',f)
            self.assertIn('om_paid matches 1 if score @s owzc_level matches 3..',f['player'])
            self.assertIn('run give @s minecraft:stone_pickaxe[custom_model_data=423215',f['qualify'])
            self.assertLess(f['qualify'].index('run give @s'),f['qualify'].index('tag @s add'))
            self.assertIn('if score #build owz_state matches 2 in minecraft:overworld run function origins_forge:install',f['tick'])
            for q in (1,2,3):
                smelt=f[f'smelt/1/{q}']
                self.assertIn(f'quality:{q},ore:1b',smelt)
                self.assertIn(f'quality:{q},ingot:1b',smelt)
                self.assertLess(smelt.index('run give @s'),smelt.rindex('clear @s'))
                repair=f[f'repair/1/{q}']
                self.assertIn(f'add @s owzf_uses {6+q*2}',repair)
                self.assertIn(f'quality:{q},ingot:1b',repair)
                self.assertIn('owzf_uses matches 19..',repair)
            manifest['realms'][0]['seams'][0]['feet']=[2,10,8]
            with self.assertRaises(ValueError):placements(manifest,file)
            manifest['voxel_sha256']='forged'
            with self.assertRaises(ValueError):placements(manifest,file)

    def test_recovery_spends_the_two_lowest_authentic_ore_and_never_upgrades(self):
        f=build([('Articuno',(2,10,8),[])])
        route=f['smelt/frostiron_recovery']
        self.assertIn('tag=owzf.qualified,x=2.5,y=10,z=8.5,distance=..4,scores={owz_realm=1}] if score @s owzf_work matches 8',f['player'])
        self.assertIn('owzf_uses matches 0..2',route)
        self.assertIn('weapon.mainhand minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge:{tier:2}}]',route)
        for q in (1,2,3):
            self.assertIn(f'owzf_recover{q} run clear @s minecraft:raw_iron[custom_model_data=423213,custom_data={{origins_forge:{{realm:1,quality:{q},ore:1b}}}}] 0',route)
        branches=[]
        for line in route.splitlines():
            if 'run return run function' in line:
                branches.append((re.findall(r'owzf_recover([1-3]) matches ([12])\.\.',line),line.rsplit(':',1)[1]))
        for counts in product(range(4),repeat=3):
            grades=[str(q) for q,n in enumerate(counts,1) for _ in range(n)]
            hit=next((name for tests,name in branches if all(counts[int(q)-1]>=int(n) for q,n in tests)),None)
            if len(grades)<2:
                self.assertIsNone(hit)
                continue
            expected=''.join(grades[:2])
            self.assertEqual(hit,'smelt/recovery/'+expected)
            effect=f[hit]
            self.assertLess(effect.index(':space'),effect.index('run give @s'))
            self.assertEqual(effect.count('run give @s'),1)
            self.assertIn('minecraft:iron_ingot[custom_model_data=423214,custom_data={origins_forge:{realm:1,quality:1,ingot:1b}}',effect)
            self.assertLess(effect.index('owzf_okay matches 1'),effect.index('clear @s'))
            debit=re.findall(r'quality:([1-3]),ore:1b\}\}\] ([12])',effect)
            self.assertEqual(''.join(q*int(n) for q,n in debit),expected)
            self.assertNotIn('owzf_uses',effect)
        self.assertNotIn('smelt/frostiron_recovery',build())
        self.assertNotIn('smelt/frostiron_recovery',build([('Zapdos',(2,10,8),[])]))

    def test_claim_and_persistence_are_shared_not_per_player_resources(self):
        f=build()
        hit=f['hit/1']
        self.assertLess(hit.index('The seam is reserved'),hit.index(f'add {NODE} owzf_hits 1'))
        self.assertIn('owzf_delta matches 8..14',hit)
        self.assertIn('owzf_mining matches 1..',hit)
        self.assertIn('tier:2',hit)
        self.assertIn('owzf_due <= #global owzf_now',f['node'])
        self.assertIn(f'add {NODE} owzf_due 800',f['ore/1'])
        self.assertNotIn('setblock','\n'.join(f.values()))
        self.assertNotIn('scoreboard players add @s owzf_work',f['qualify'])


if __name__=='__main__':unittest.main()
