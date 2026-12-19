"""Verify the candidate contract and, with exact sources, the compiler entrypoint."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dove_gully_windbreak import ROAD_N, ROAD_S, resolve_site, sculpt, pinned, tops, connected_columns

WORLD=Path(__file__).resolve().parents[1]
REPORT=WORLD/'qa/evidence/Dove-Gully-Windbreak-Offline.json'


class DoveWindbreakTest(unittest.TestCase):
    def test_same_old_rim_with_different_insertion_order(self):
        source={(-1674+j,110+(z-840)//32,z):'basalt'
                for z in range(798,937) for j in range(7)}
        m=sculpt(source)
        self.assertEqual(m,sculpt(dict(reversed(list(source.items())))))
        self.assertTrue(connected_columns(tops(m)))
        self.assertFalse(set(tops(m)) & set(tops(source)))
        self.assertGreater(len(m),35_000)

    def test_missing_or_altered_source_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'room.json'
            p.write_text('{"data":"altered source"}')
            with self.assertRaisesRegex(ValueError,'Unexpected bytes'):
                pinned(p,'0'*64)
        with self.assertRaisesRegex(ValueError,'flat central footprint'):
            resolve_site({})

    def test_separate_grounded_exits_to_preserved_road(self):
        q=json.loads(REPORT.read_text())
        paths=[list(map(tuple,path)) for path in q['disjointReciprocalRetreats']]
        self.assertEqual({p[-1] for p in paths},{ROAD_N,ROAD_S})
        self.assertEqual({len(p)-1 for p in paths},{165,157})
        self.assertEqual(paths[0][0],paths[1][0])
        self.assertFalse(set(paths[0][1:]) & set(paths[1][1:]))
        joins=q['inheritedBankJoins']
        self.assertGreaterEqual(abs(joins[0][2]-joins[1][2]),27)
        for path in paths:
            for (x,y,z),(a,b,c) in zip(path,path[1:]):
                self.assertEqual(abs(x-a)+abs(z-c),1)
                self.assertLessEqual(abs(y-b),1)
        self.assertEqual(q['signedRoadDistancesUnchanged'],81)
        self.assertEqual(q['reachableAddedColumns'],q['addedColumns'])
        for k in ('liveRuntime','spawnAuthority','clientVerified','install'):
            self.assertIs(q[k],False)

    @unittest.skipUnless(os.environ.get('ORIGINS_WINDBREAK_INPUTS'),'exact sources not provided')
    def test_public_compile_entrypoint_produces_exact_geometry_and_report(self):
        sources=Path(os.environ['ORIGINS_WINDBREAK_INPUTS'])
        with TemporaryDirectory() as d:
            out=Path(d)/'windbreak'
            subprocess.run([sys.executable,'-B',str(WORLD/'moltres/dove_gully_windbreak.py'),
                            '--mask',str(sources/'Continental-Masks.json.gz'),
                            '--redwash',str(sources/'Redwash-Quarry-Sparse-Job.json'),
                            '--ashford',str(sources/'ashford'),
                            '--bank',str(sources/'bank/dove-gully-bank-job.json'),
                            '--out',str(out)],check=True,timeout=120)
            q=json.loads(REPORT.read_text())
            exact_report={k:v for k,v in q.items() if k!='officialCombinedAnvilRead'}
            self.assertEqual(json.loads((out/REPORT.name.replace('-Offline','-Proof')).read_text()),
                             exact_report)
            self.assertEqual(hashlib.sha256((out/'Dove-Gully-Windbreak-Sparse-Job.json').read_bytes()).hexdigest(),
                             q['jobSHA256'])


if __name__=='__main__':
    unittest.main()
