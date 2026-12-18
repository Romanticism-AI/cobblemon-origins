import json
from pathlib import Path
import tempfile
import unittest

from alpha_battle_inventory import ROOMS, ROOT, WHITEOUT_RECEIPT, load_roster, rows, validate_evidence


class AlphaBattleInventory(unittest.TestCase):
    def test_exact_whiteout_claim_is_bounded_and_cannot_transfer(self):
        receipt=ROOT/WHITEOUT_RECEIPT
        r=validate_evidence('whiteout','stock_no_player_spawn',receipt)
        self.assertEqual(r['status'],'EXACT_NO_PLAYER_STOCK_SPAWN_AND_CLEANUP_ONLY')
        for key in ('battleQualified','authenticatedPlayerQualified','rewardQualified'):
            self.assertFalse(r[key])
        for room in ROOMS-{'whiteout'}:
            self.assertEqual(validate_evidence(room,'stock_no_player_spawn',receipt)['status'],
                             'NO_EXACT_REVIEWED_STOCK_SPAWN')

    def test_npc_vanilla_forged_native_and_unknown_never_promote(self):
        with tempfile.TemporaryDirectory() as tmp:
            madeup=Path(tmp)/'madeup.json'
            madeup.write_text(json.dumps({'native':True,'auth':True,'loot':True,'result':'VICTORY'}))
            for room in ROOMS:
                for kind in ('npc_only','vanilla_bot','zero_client_boot','signed_terrain','parser',
                             'authenticated_receipt','native_battle','reward_receipt','unknown',[]):
                    with self.subTest(room=room,kind=kind):
                        decline=validate_evidence(room,kind,madeup)
                        self.assertFalse(decline['battleQualified'] or decline['rewardQualified']
                                         or decline['authenticatedPlayerQualified'])
            self.assertEqual(validate_evidence('whiteout','stock_no_player_spawn',madeup)['status'],
                             'UNREVIEWED_STOCK_SPAWN')
            link=Path(tmp)/'link.json'
            link.symlink_to(ROOT/WHITEOUT_RECEIPT)
            self.assertEqual(validate_evidence('whiteout','stock_no_player_spawn',link)['status'],
                             'UNREVIEWED_STOCK_SPAWN')
            self.assertEqual(validate_evidence('unknown','native_battle',madeup)['status'],'UNKNOWN_DUNGEON')

    def test_coordinate_and_authority_boundaries_are_separate(self):
        doc=json.loads((ROOT/'encounters/milestones.json').read_bytes())
        placements={}
        for p in load_roster().PINS:
            if 'placements' in p:
                placements.update(json.loads((ROOT/p).read_bytes())['rooms'])
        stock={d['id']:{'id':d['id'],'name':d['name'],'family':d['guardian']['family'],'status':'proposed',
                         'level':d['level'],'species':'cobblemon:'+d['guardian']['species'].lower(),
                         'speciesAssetSHA256':'dry_unit_placeholder','guardianFeet':placements[d['id']]['anchors'].get('guardian')}
               for d in doc['dungeons']}
        white=validate_evidence('whiteout','stock_no_player_spawn',ROOT/WHITEOUT_RECEIPT)
        r={row['id']:row for row in rows(doc,placements,stock,white)}
        self.assertEqual(set(r),ROOMS)
        self.assertEqual(r['whiteout']['entrance']['authoredRealmLocal'],[95,122,744])
        self.assertEqual(r['whiteout']['entrance']['assembledOverworldBlockAnchor'],[-662,156,-2324])
        self.assertEqual(r['whiteout']['guardianSeat']['coordinates'],[-611,162,-2253])
        self.assertEqual(r['whiteout']['requiresPriorNativeMilestone'],'iceglass')
        for key in r:
            self.assertIsNone(r[key]['approvedEncounterCandidate'])
            self.assertIsNone(r[key]['authorizedRewardPolicy'])
            self.assertFalse(r[key]['nativeBattleVerified'])
        doc['dungeons'][0]['rewardPolicy']='bad'
        with self.assertRaises(ValueError):
            rows(doc,placements,stock,white)
