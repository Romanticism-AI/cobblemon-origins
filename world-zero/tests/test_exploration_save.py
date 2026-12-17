"""The vanilla visual inspection save is safe to unpack as a distinct new world."""
import gzip
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_exploration_save import make_level
from save_evidence import NBT


class ExplorationMeta(unittest.TestCase):
    def test_no_player_no_automation_and_exact_spawn(self):
        payload=make_level((-1176,116,-502))
        self.assertEqual(payload,make_level((-1176,116,-502)))
        data=NBT(gzip.decompress(payload)).root()['Data']
        self.assertEqual([-1176,116,-502],[data['Spawn'+x] for x in 'XYZ'])
        self.assertEqual(3955,data['DataVersion'])
        self.assertEqual({'Enabled':['vanilla'],'Disabled':[]},data['DataPacks'])
        self.assertEqual(0,data['allowCommands'])
        self.assertEqual('0',data['GameRules']['spawnRadius'])
        self.assertNotIn('Player',data)
        self.assertEqual({'NeedsStateScanning':1,'DragonKilled':0,'PreviouslyKilled':0},data['DragonFight'])
        self.assertEqual('minecraft:flat',
            data['WorldGenSettings']['dimensions']['minecraft:overworld']['generator']['type'])


    def test_private_adventure_is_separate_and_single_pack(self):
        data=NBT(gzip.decompress(make_level((-90,76,-101),survival_trial=True))).root()['Data']
        self.assertEqual(2,data['GameType'])
        self.assertEqual([-90,76,-101],[data['Spawn'+x] for x in 'XYZ'])
        self.assertEqual(['vanilla','file/ORIGINS-Canonical-Arrival-OFF.zip'],data['DataPacks']['Enabled'])
        self.assertEqual(0,data['allowCommands'])
        self.assertNotIn('Player',data)
