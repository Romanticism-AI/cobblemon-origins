import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from private_alpha_readiness import authority, report, validate, verify_stage, ROOT, REVIEWED, GEO, SOURCE


class ExactAlphaGate(unittest.TestCase):
    def test_readiness_is_not_equivalent_to_green_previews(self):
        r=report()
        self.assertFalse(r['ready'])
        self.assertEqual(len(r['previewOnly']),5)
        self.assertEqual(len(r['previewOnly']['sealed']['closedGateValues']),35)
        self.assertEqual(len(r['unmet']),10)
        self.assertEqual(len(r['unmet']['rooted_dungeon_battles']['dungeons']),9)
        self.assertTrue(all(x['status']=='UNMET' for x in r['unmet'].values()))
        self.assertTrue(all(not x['countsAsAuthenticated'] for x in r['previewOnly'].values()))

    def test_never_promote_preview_or_an_unregistered_identity(self):
        for tier in ('vanilla_bots','stock_npc_only','parser','screenshot','atlas','fabric_no_client'):
            self.assertFalse(authority(tier))
        with self.assertRaises(ValueError):
            authority('authenticated_player')
        for review in REVIEWED:
            receipt=json.loads((ROOT/review.path).read_bytes())
            edited=dict(receipt)
            key={'sealed':'joinedPlayers','whiteout':'battle','kettlecut':'authentic_players_verified',
                 'stock':'playerActors','priest':'microsoftAuthenticated'}[review.key]
            edited[key]=True if receipt[key] is False else 1
            with self.subTest(receipt=review.key),self.assertRaises(ValueError):
                validate(review,edited)

    def test_bait_receipt_and_new_or_altered_revision_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            candidate=root/REVIEWED[0].path
            candidate.parent.mkdir(parents=True)
            candidate.write_text(json.dumps({'schema':'alpha','ready':True,'microsoftAuthenticated':True}))
            with self.assertRaises(ValueError):
                report(root=root)
        with self.assertRaises(ValueError):
            verify_stage({'geometrySha256':'unknown','sourceZipSha256':SOURCE,'canonicalPacks':{}})
        with self.assertRaises(ValueError):
            verify_stage({'geometrySha256':GEO,'sourceZipSha256':SOURCE,
                          'canonicalPacks':{str(i):'tampered' for i in range(18)}})

    def test_cli_separates_gate_exit_from_report_only(self):
        run=[sys.executable,'-B',str(ROOT/'qa/private_alpha_readiness.py')]
        gate=subprocess.run(run,capture_output=True,text=True)
        diagnostic=subprocess.run(run+['--report-only'],capture_output=True,text=True)
        self.assertEqual(gate.returncode,2)
        self.assertEqual(diagnostic.returncode,0)
        self.assertEqual(json.loads(gate.stdout),json.loads(diagnostic.stdout))
        self.assertFalse(json.loads(diagnostic.stdout)['ready'])
