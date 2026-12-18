"""Exact local offline fixtures, not a launch/EULA test."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from compose_private_three_expansions import (GEOMETRY, OPTIONS, LEVEL, GUARD, SIGN, MANIFEST,
    WORLD, SOURCE, compose, differential, sha)

HERE=os.getenv('ORIGINS_THREE_OFFLINE_EVIDENCE')

class ThreeOffline(unittest.TestCase):
    def test_original_expansions_only(self):
        self.assertEqual(set(OPTIONS),{'region/r.-3.4.mca','region/r.-4.-2.mca','region/r.1.1.mca'})
        self.assertTrue(OPTIONS['region/r.-4.-2.mca'][2].startswith('52f56e'))
        self.assertTrue(OPTIONS['region/r.-3.4.mca'][2].startswith('31350ce5'))
        self.assertEqual(sum(p[5] for p in OPTIONS.values()),29337)
        self.assertEqual(sum(p[6] for p in OPTIONS.values()),148605)

    @unittest.skipUnless(HERE,'requires exact local private offline artifacts')
    def test_staged_compare_and_negative_wrong_package(self):
        out=Path(HERE)
        fixtures=out.parent
        source=fixtures/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip'
        base=fixtures/'reviewed-six/ORIGINS-Private-Reviewed-Six-Geometry.zip'
        split=fixtures/'rushwater-splitreed-survey/Splitreed-Region.zip'
        kiln=fixtures/'kilnward-fumarole/Kilnward-Fumarole-Private.zip'
        geo=out/'Three-Geometry.zip'
        stage=out/'Three-Stage-Dry'
        proof=json.loads((out/'Three-Offline-Proof.json').read_bytes())
        self.assertEqual((sha(source.read_bytes()),sha(base.read_bytes())),(SOURCE,GEOMETRY))
        self.assertEqual(proof['geometrySha256'],sha(geo.read_bytes()))
        self.assertTrue(proof['officialMojangOfflineDecode'])
        self.assertFalse(proof['combinedNativePlayVerified'])
        self.assertEqual(json.loads((stage/GUARD).read_text()),proof['disposableCompare'])
        self.assertFalse(any((stage/f).exists() for f in ('eula.txt','server.jar','logs',WORLD+'/playerdata')))
        with ZipFile(source) as a, ZipFile(geo) as g, ZipFile(out/'Three-Overlay.zip') as overlay:
            locator=json.loads(a.read('World-Region-SHA256.json'))
            changed={n for n in locator['regions'] if a.read(WORLD+'/'+n)!=g.read(n)}
            self.assertEqual(changed,set(OPTIONS))
            self.assertEqual(len(locator['regions'])-len(changed),39)
            self.assertEqual(set(overlay.namelist()),{*OPTIONS,MANIFEST})
            for n in OPTIONS:
                self.assertEqual(g.read(n),overlay.read(n))
                x=differential(n,a.read(WORLD+'/'+n),g.read(n),OPTIONS[n][5:])
                self.assertEqual(x['occupied_columns_changed'],0)
            expected=json.loads(a.read('Trial-Verification.json'))['pack_sha256']
            self.assertEqual(len(expected),18)
            del expected[SIGN]
            actual={p.name:sha(p.read_bytes()) for p in (stage/WORLD/'datapacks').iterdir()}
            self.assertEqual(actual,expected)
            self.assertEqual((stage/WORLD/'level.dat').read_bytes(),a.read(WORLD+'/level.dat'))
            self.assertEqual(sha((stage/WORLD/'level.dat').read_bytes()),LEVEL)
        # Treat an authentic but wrong regional overlay as a hard rejection;
        # there should be no generated geometry, dry stage, or audit call.
        with tempfile.TemporaryDirectory() as t, patch('compose_private_three_expansions.audit') as audit:
            t=Path(t)
            with self.assertRaisesRegex(ValueError,'nonexact original expansion'):
                compose(base,source,split,split,kiln,None,None,t/'g.zip',t/'o.zip',t/'p.json',t/'stage')
            self.assertFalse(any(t.iterdir()))
            audit.assert_not_called()

if __name__=='__main__':
    unittest.main()
