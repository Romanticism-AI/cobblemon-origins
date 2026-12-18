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


class ExactTwelveGate(unittest.TestCase):
    def test_no_structural_or_revision_fallback(self):
        from private_alpha_readiness import TWELVE, verify_twelve_stage, TWELVE_GEO
        with self.assertRaisesRegex(ValueError,'explicit pristine stage'):
            report(candidate=TWELVE)
        with self.assertRaisesRegex(ValueError,'not pre-parsed evidence'):
            report(candidate=TWELVE,staged={'geometrySha256':TWELVE_GEO,'ready':True})
        with self.assertRaisesRegex(ValueError,'unknown exact'):
            report(candidate='thirteen-fields')
        with self.assertRaisesRegex(ValueError,'not the exact Twelve Fields'):
            verify_twelve_stage({'schema':'origins/private-nine-fields-fabric-stage/1',
                                 'geometrySha256':GEO,'sourceZipSha256':SOURCE})
        run=[sys.executable,'-B',str(ROOT/'qa/private_alpha_readiness.py'),'--candidate',TWELVE,'--report-only']
        result=subprocess.run(run,capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('cannot reuse Nine Fields evidence',result.stderr)

    def test_twelve_policy_only_counts_exact_native_compatibility(self):
        from unittest.mock import patch
        from private_alpha_readiness import TWELVE, TWELVE_GEO
        # Model only report routing; the separate command dry-checks actual pristine Anvil/runtime bytes.
        _,staged=self.native_inputs()
        with patch('private_alpha_readiness.inspect_twelve',return_value=staged) as inspect, \
             patch('private_alpha_readiness.verify_twelve_stage') as verify:
            r=report(candidate=TWELVE,stage_path=Path('stage'),cache_path=Path('cache'))
        inspect.assert_called_once_with(Path('stage'),Path('cache'))
        verify.assert_called_once_with(staged)
        self.assertEqual(r['target']['geometrySha256'],TWELVE_GEO)
        self.assertFalse(r['ready'])
        self.assertNotIn('previewOnly',r)
        self.assertEqual(set(r['historicalPartial']),{'whiteout','kettlecut'})
        self.assertEqual(set(r['excludedHistoricalProofs']),{'sealed','stock','priest'})
        self.assertTrue(all(not source['countsAsAuthenticated'] for source in r['historicalPartial'].values()))
        self.assertTrue(r['exactTargetNativeCompatibility']['nativeBootVerified'])
        self.assertFalse(r['exactTargetNativeCompatibility']['countsAsAuthenticated'])
        self.assertEqual(r['exactTargetNativeCompatibility']['closedGatesObservedLive'],35)
        self.assertEqual(r['exactTargetNativeCompatibility']['canonicalPacksObserved'],18)
        self.assertEqual(r['exactTargetNativeCompatibility']['signedWitnessesObservedLive'],58)
        self.assertEqual(len(r['unmet']),10)
        self.assertNotIn('exact_candidate_live_boot',r['unmet'])
        self.assertTrue(all(row['status']=='UNMET' for row in r['unmet'].values()))
        self.assertEqual(len(r['unmet']['rooted_dungeon_battles']['dungeons']),9)

    @staticmethod
    def native_inputs():
        from private_alpha_readiness import TWELVE_NATIVE_PATH
        d=json.loads((ROOT/TWELVE_NATIVE_PATH).read_bytes())
        row=d['rounds'][0]
        staged={'changedRegions':d['changedRegions'],
                'canonicalPacks':dict.fromkeys(row['actualEnabledCanonicalPacks']),
                'signedWitnesses':{name:{k:v for k,v in site.items() if k!='loadedAndExact'}
                                   for name,site in row['loadedWitnesses'].items()}}
        return d,staged

    def test_native_boundary_rejects_player_or_revision_upgrade(self):
        from private_alpha_readiness import validate_twelve_native
        d,staged=self.native_inputs()
        self.assertTrue(validate_twelve_native(d,staged)['nativeBootVerified'])
        for field,value in (('joinedPlayers',1),('authenticatedLoginVerified',True),('gameplayVerified',True),
                            ('wildActions',True),('stageSha256','wrong'),('optionalPacksLoaded',True)):
            with self.subTest(field=field),self.assertRaises(ValueError):
                validate_twelve_native({**d,field:value},staged)

    def test_native_boundary_rejects_missing_or_altered_closure_proofs(self):
        from private_alpha_readiness import validate_twelve_native
        d,staged=self.native_inputs()
        row=d['rounds'][0]
        witness=next(iter(row['loadedWitnesses']))
        for field,value in (('enrolledClients',1),('cleanExit',False),('allDimensionsSaved',False),
                            ('noLeakedChunkTickets',False),('actualEnabledCanonicalPacks',[]),
                            ('gates',{**row['gates'],'#armed/owca_gate':1}),
                            ('loadedWitnesses',{**row['loadedWitnesses'],witness:{'loadedAndExact':False}})):
            with self.subTest(field=field),self.assertRaises(ValueError):
                validate_twelve_native({**d,'rounds':[{**row,field:value}]},staged)
