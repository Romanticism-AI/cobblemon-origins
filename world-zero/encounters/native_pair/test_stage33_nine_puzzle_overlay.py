import json,os,re,tempfile,unittest
from pathlib import Path
from build_stage33_nine_puzzle_overlay import *
from audit_stage33_nine_puzzles import audit

class Stage33PuzzleOverlay(unittest.TestCase):
    def test_retained_exact_geometry(self):
        raw=Path(__file__).with_name('stage33-nine-puzzle-geometry-review.json').read_bytes()
        self.assertEqual(digest(raw),PUZZLE_GEOMETRY)
        p=json.loads(raw);self.assertTrue(p['allNineCompatible']);self.assertFalse(p['activation'])
        self.assertEqual({r['site'] for r in p['rows']},set(GATES))
        self.assertTrue(all(r['status']=='compatible' for r in p['rows']))
        rows={r['site']:r['details'] for r in p['rows']}
        self.assertEqual(rows['cinderline']['paths'],[2,5,5])
        self.assertEqual(rows['iceglass']['paths'],{'east':[22,11,40],'west':[22,11,40]})
        self.assertEqual(len(rows['reedglass']['mutatedAirCells']),5)
        self.assertEqual(len(rows['fulgar']['tracks']),2)
    def test_off_actual_overlay_evidence(self):
        p=json.loads((ROOT/'qa/evidence/Dec22-Stage33-Nine-Puzzle-Overlay-Offline.json').read_bytes())
        self.assertEqual(p['archive'],OVERLAY_ONLY_SHA);self.assertEqual(p['oldRoomProvider'],BASE_ROOM);self.assertEqual(p['replacementRoomProvider'],CURRENT_ROOM)
        self.assertEqual(p['oldRoomProvider'],stage_packs()[ROOM]);self.assertEqual(p['controller']['independentPeerPuzzleGuards'],9)
        self.assertEqual(len(p['overlayMembers']),11);self.assertEqual(len(p['historicalProviderComparison']),9)
        self.assertTrue(all(x['unchanged'] for x in p['historicalProviderComparison'].values()))
        self.assertEqual(len(p['expectedCandidate43Members']),43)
        self.assertEqual(p['expectedCandidate43PacksetSha256'],sha256(canonical(p['expectedCandidate43Members'])[:-1]).hexdigest())
        self.assertFalse(p['full43CompositionAudited']);self.assertFalse(p['stage33Repinned']);self.assertFalse(p['installed'])
        self.assertEqual(p['officialOfflineParser']['rejected'],0);self.assertEqual(p['staticReferenceAudit']['functions'],p['officialOfflineParser']['functions'])
    def test_fresh_gangboard_guard_and_unchanged_mutation_coordinates(self):
        # Pure compiler branch check only, metadata fixture never emitted.
        historical,_=ga._build_verified({'fixture':True});fresh,_=ga._build_verified({'fixture':True},stage33=True)
        prefix='data/origins_reedglass_gangboard/function/'
        self.assertNotIn(prefix+'current_scope.mcfunction',historical)
        scope=fresh[prefix+'current_scope.mcfunction'].decode()
        self.assertIn('ocs_role=1',scope);self.assertIn('owzp_class=1..6',scope)
        self.assertIn('score @s ocs_nonce = @s ocs_seen',scope);self.assertIn('score @s ocs_deaths = @s ocs_dm',scope)
        self.assertIn('score @s owzp_lv >= @s ocs_level',scope);self.assertIn('function origins_starter:authority/read',scope)
        def mutations(files):
            matches=set()
            for k,v in files.items():
                if k.endswith('.mcfunction'):
                    lines=v.decode().splitlines()
                    for l in lines:
                        for m in re.finditer(r'\bsetblock (-?\d+) (-?\d+) (-?\d+) minecraft:(\w+) (keep|replace)',l):
                            matches.add(m.groups())
            return matches
        self.assertEqual(mutations(fresh),mutations(historical))
        expected={tuple(map(str,p)) for lane in ga.LANES.values() for p in lane['plates']}
        self.assertEqual({x[:3] for x in mutations(fresh)},expected)
        self.assertEqual({x[3] for x in mutations(fresh)},{'air','dark_oak_planks'})
        for k in ('west','east'):self.assertIn('unless function origins_reedglass_gangboard:current_scope',fresh[prefix+'choose/'+k+'.mcfunction'].decode())
        self.assertIn('unless function origins_reedglass_gangboard:known',fresh[prefix+'stow/quiet.mcfunction'].decode())
    @unittest.skipUnless(os.getenv('ORIGINS_STAGE33_DUNGEONS'),'exact canonical raw jobs not staged')
    def test_rebuilt_corrected_providers(self):
        source=Path(os.environ['ORIGINS_STAGE33_DUNGEONS'])
        with tempfile.TemporaryDirectory() as t:
            _,pins,controller,historical=providers(source,Path(t))
            proof=json.loads((ROOT/'qa/evidence/Dec22-Stage33-Nine-Puzzle-Overlay-Offline.json').read_bytes())
            self.assertEqual(pins,proof['overlayMembers']);self.assertEqual(controller,proof['controller']);self.assertEqual(historical,proof['historicalProviderComparison'])
    @unittest.skipUnless(os.getenv('ORIGINS_STAGE33_DUNGEONS') and os.getenv('ORIGINS_STAGE33_GUARDIAN'),'exact Stage33 native archive and original jobs not staged')
    def test_rebuilt_nine_physical_proof(self):
        result=canonical(audit(Path(os.environ['ORIGINS_STAGE33_GUARDIAN']),Path(os.environ['ORIGINS_STAGE33_DUNGEONS'])))
        self.assertEqual(result,Path(__file__).with_name('stage33-nine-puzzle-geometry-review.json').read_bytes())
if __name__=='__main__':unittest.main()
