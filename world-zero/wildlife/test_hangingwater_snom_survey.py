import json
import os
from pathlib import Path
import unittest

from hangingwater_snom_survey import BED, NS, RETURN, STAND, build, verify


class HangingwaterSnowlip(unittest.TestCase):
    def test_exact_native_looking_at_and_personal_ephemeral_return(self):
        p=dict(pins=[(*STAND,'tuff'),(*BED,'snow_block'),(*RETURN,'stone')],eyeRayVoxels=[BED])
        f=build(p);base=f'data/{NS}/function/'
        read=f[base+'read.mcfunction']
        back=f[base+'return.mcfunction']
        player=f[base+'player.mcfunction']
        native=json.loads(f[f'data/{NS}/predicate/see_snom.json'])
        native_target=native['predicate']['type_specific']['looking_at']
        self.assertEqual(native_target['type'],'cobblemon:pokemon')
        self.assertIn('Tags:["owhc.specimen"]',native_target['nbt'])
        self.assertIn('Level:5',native_target['nbt'])
        self.assertIn('unless score #count owhc_ctl matches 1 run return 0',read)
        self.assertIn(f'unless predicate {NS}:see_snom run return 0',read)
        self.assertIn('scoreboard players operation @s owhc_observer = @s owze_id',read)
        self.assertIn('scoreboard players add @s owhc_until 600',read)
        self.assertIn('unless score @s owhc_observer = @s owze_id run return 0',back)
        self.assertIn('unless score @s owhc_until > #now owhc_ctl run return 0',back)
        self.assertIn('x=-1641.5,y=122,z=-1681.5,distance=..0.55',back)
        self.assertIn('unless dimension minecraft:overworld',player)
        self.assertNotIn('OnGround',player)
        self.assertIn('owzp_lv=5..6',f[base+'eligible.mcfunction'])
        self.assertIn('owz_realm=1',f[base+'eligible.mcfunction'])
        self.assertIn('set #armed owhc_ctl 0',f[base+'load.mcfunction'])
        lines=''.join(v for k,v in f.items() if k.endswith('.mcfunction'))
        for command in ('spawnpokemon','summon ','give @','experience add','kill @','forceload','tag @','setblock','damage '):
            self.assertNotIn(command,lines)
        stock=build(p,stock=True)
        self.assertFalse(any('/tags/function/' in k for k in stock))
        codec=json.loads(stock[f'data/{NS}/advancement/parser_only.json'])
        self.assertEqual(codec['criteria']['p']['conditions']['player'][0],
                         json.loads(stock[f'data/{NS}/predicate/see_snom.json']))

    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_exact_natural_cirque_bed_and_independent_middle_timing(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        args=(w/'origins-stage33-fixtures/ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              w/'origins-canonical-approved-trial/fields-six/Hangingwater-Cirque-Proof.json',
              w/'origins-canonical-approved-trial/catalog.json',
              w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        p=verify(*args)
        self.assertEqual((p['dryHomeEdges'],p['toIceglassDryEdges'],p['eyeDistance']),(2808,804,5.947))
        self.assertEqual(p['originalBrackets']['kettlecut'],{'Hoothoot':2224,'Bergmite':2240})
        self.assertEqual(p['originalBrackets']['iceglass'],3322)
        self.assertEqual((len(p['pins']),len(p['withdraw'])-1,p['minBedProtection']),(11,8,6))
        self.assertEqual((p['dominantFloor'],p['dominantFloorCount']),('snow_block',7))
        self.assertFalse(p['includesSpecimenProvider'])
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(args[1],*args[1:])


if __name__=='__main__':
    unittest.main()
