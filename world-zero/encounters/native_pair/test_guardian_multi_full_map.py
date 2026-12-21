from pathlib import Path
from hashlib import sha256
import json
import unittest
from verify_guardian_multi_full_map import ROOM,MAPS,REGIONS,CHANGED

ROOT=Path(__file__).parent
PINS={'V1':'203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003',
      'V3':'e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416',
      'V3-PHYSICAL':'4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e',
      'V3-PHYSICAL-STARTERS':'c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be',
      'V3-PHYSICAL-COMMERCIAL':'b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b'}
class FullMapTests(unittest.TestCase):
    def test_separate_exact_full_map_scopes(self):
        room=(ROOT/'guardian_multi_arenas.json').read_bytes()
        self.assertEqual(sha256(room).hexdigest(),ROOM)
        old={r['site']:r for r in json.loads(room)['rows']}
        parsed={}
        for version,digest in PINS.items():
            raw=(ROOT/f'guardian_multi_arenas-full-{version.lower()}.json').read_bytes()
            self.assertEqual(sha256(raw).hexdigest(),digest)
            d=json.loads(raw);self.assertEqual(d['mapGeometrySha256'],MAPS[version])
            self.assertEqual(d['priorRoomManifestSha256'],ROOM)
            self.assertTrue(d['explicitMapScopeRequired']);self.assertFalse(d['activation'])
            self.assertFalse(d['nativeInstalled']);self.assertFalse(d['visualApproval'])
            self.assertEqual(sum(len(x['witnesses']) for x in d['rows']),1038)
            for r in d['rows']:
                site=r['site'];before=old[site]
                self.assertEqual(r['regionSha256'],REGIONS[site]);self.assertEqual(r['priorRegionSha256'],before['regionSha256'])
                self.assertNotEqual(r['regionSha256'],r['priorRegionSha256'])
                for key in ('guardian','support','first','second','combine','retreats','rays'):self.assertEqual(r[key],before[key])
                prior={tuple(x[:3]):x[3] for x in before['witnesses']}
                new={tuple(x[:3]):x[3] for x in r['witnesses']}
                self.assertEqual(prior.keys(),new.keys())
                self.assertEqual({p:(v,new[p]) for p,v in prior.items() if v!=new[p]},CHANGED if site=='cinderline' else {})
            parsed[version]=d
        self.assertNotEqual(parsed['V1']['mapGeometrySha256'],parsed['V3']['mapGeometrySha256'])
        self.assertEqual(len({x['mapGeometrySha256'] for x in parsed.values()}),5)
        self.assertEqual(parsed['V1']['rows'],parsed['V3']['rows'])
        self.assertEqual(parsed['V3']['rows'],parsed['V3-PHYSICAL']['rows'])
        self.assertEqual(parsed['V3-PHYSICAL']['rows'],parsed['V3-PHYSICAL-STARTERS']['rows']) # same region bytes, separate archive scope
        self.assertEqual(parsed['V3-PHYSICAL-STARTERS']['rows'],parsed['V3-PHYSICAL-COMMERCIAL']['rows'])
        self.assertFalse(parsed['V3-PHYSICAL-COMMERCIAL']['operatorPacksetAuthority'])
        self.assertTrue(parsed['V3-PHYSICAL-COMMERCIAL']['explicitSeparatePacksetApprovalRequired'])
if __name__=='__main__':unittest.main()
