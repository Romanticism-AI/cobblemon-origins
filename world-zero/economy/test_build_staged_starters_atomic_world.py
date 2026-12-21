import os,unittest,json
from pathlib import Path
import build_staged_starters_atomic_world as m
from stormfern_usable_repair_reserve import read

class LatestStage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('GEOMETRY','REVIEW','ORIGINAL','EXPANDED','CANONICAL','ROUTES','REGIONAL','CODEC','SERVER','STAGED')
        if not all(os.getenv('ORIGINS_STARTERS_STAGE_'+n) for n in names):raise unittest.SkipTest('exact starter stage inputs required')
        cls.paths=tuple(Path(os.environ['ORIGINS_STARTERS_STAGE_'+n]) for n in names);cls.args=tuple(p.read_bytes() for p in cls.paths[:8]);cls.raw=cls.paths[9].read_bytes()

    def test_actual_stage_rebuild_metadata_and_no_enabled_optional(self):
        raw,proof=m.assemble(*self.args,'/usr/bin/java',self.paths[8]);self.assertEqual(raw,self.raw);self.assertEqual(m.prior.source.current.c.sha(raw),'30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75')
        self.assertEqual(proof['stagedLevelDatSha256'],m.LEVEL);self.assertTrue(proof['priorStagedLevelDatBytesExact']);self.assertEqual(proof['enabled'],['vanilla']);self.assertEqual(len(proof['orderedDisabled']),29)
        self.assertEqual(proof['preservedSignedDistances'],42);self.assertEqual(proof['priorExactAbsoluteGuardsTransferred'],1482);self.assertEqual(proof['realLatestPackAudit']['references'],2228)
        files=read(raw,m.prior.source.current.c.sha(raw));self.assertEqual(len([k for k in files if '/datapacks/' in k]),29);self.assertEqual(len([k for k in files if '/region/' in k]),55)
        self.assertFalse(any('/playerdata/' in k or '/data/' in k or k.endswith(('eula.txt','server.properties','session.lock')) for k in files));self.assertFalse(proof['runtimeActivated'])

    def test_every_altered_input_refused(self):
        for i in range(8):
            args=list(self.args);args[i]+=b'\0'
            with self.subTest(i=i),self.assertRaises(ValueError):m.assemble(*args,'/usr/bin/java',self.paths[8])

if __name__=='__main__':unittest.main()
