import hashlib
import json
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
