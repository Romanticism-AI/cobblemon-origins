import json
import tempfile
import unittest
from pathlib import Path

from whiteout_npc_boundary import evidence, inspect, NPC, WHITEOUT


class WhiteoutQueueBoundary(unittest.TestCase):
    def setUp(self):
        self.whiteout=json.loads(WHITEOUT.read_bytes())
        self.npc=json.loads(NPC.read_bytes())
        self.meta={key:self.whiteout[key] for key in (
            'seat','species','sourceStage','finalGeometry','finalRegion','canonicalPacks','checkedHistoricalBlocks')}

    def test_combo_remains_denied_even_with_both_actual_separate_proofs(self):
        report=evidence(self.meta,self.whiteout,self.npc)
        self.assertEqual(report['decision'],'DENIED_NO_PLAYER_NATIVE_WILD_ENTRY')
        self.assertEqual(report['nativeStockSeatActor'],'WILD')
        self.assertEqual(report['provenQueueActors'],['NPC','NPC'])
        for field in ('registeredOrBooted','combinedNativeBattleVerified','stockBarrierAllowedForExactWhiteoutEntity',
                      'alphaOrPlayerPayoutVerified'):
            self.assertFalse(report[field])

    def test_rejects_wrong_actor_and_missing_closure(self):
        for field,value in (('seat','bad'),('species','cobblemon:poliwag'),('battle',True),('cleanStop',False),
                            ('zeroPlayers',False),('specimenIsApproved',True),('temporaryWorldDeleted',False)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                evidence(self.meta,{**self.whiteout,field:value},self.npc)
        for field,value in (('registeredNativeNPCs',1),('playerActors',1),('nativeFaints',0),
                            ('dropObserverAccepted',1),('allDimensionsSaved',False),('nativePvW',True)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                evidence(self.meta,self.whiteout,{**self.npc,field:value})

    def test_changed_historical_evidence_fails_before_stage_access(self):
        with tempfile.TemporaryDirectory() as folder:
            changed=Path(folder)/'changed.json'
            changed.write_bytes(WHITEOUT.read_bytes()+b' ')
            invalid=Path(folder)/'absent'
            with self.assertRaises(ValueError):
                inspect(invalid,invalid,invalid,invalid,prior_path=changed)
