from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import unittest
import build_review as r

class Review(unittest.TestCase):
    def spec(self):return json.loads((r.HERE/'manual.json').read_text())
    def test_exact_existing_source(self):
        c=r.source()
        self.assertEqual(c['sourceHost'],[945,69,596])
        self.assertEqual(c['sourceStand'],[946,69,596])
        self.assertEqual(c['cooldownTicks'],700)
        self.assertEqual(c['stockPerSuccess'],1)
        self.assertFalse(c['nativeAnvilRecheckedHere'])
    def test_connected_distinct_two_states(self):
        s=r.describe(self.spec())
        self.assertEqual(len(s['states']['available']),25)
        self.assertEqual(len(s['states']['recovering']),9)
        for name,parts in s['states'].items():
            self.assertEqual(len(r.components(parts)),1)
            corners=[c for p in parts for c in r.corners(p)]
            self.assertTrue(all(0<=x<=16 for c in corners for x in c))
            self.assertEqual(min(c[1] for c in corners),0.0)
            self.assertEqual(any(p['material']=='bud' for p in parts),name=='available')
        bad=self.spec();bad['states']['recovering'][0][1]='bud'
        with self.assertRaisesRegex(ValueError,'no|must not'):r.describe(bad)
        bad=self.spec();bad['states']['available'][24][2]=[15,15,15]
        with self.assertRaisesRegex(ValueError,'disconnected'):r.describe(bad)
    def test_roundtrip_original_models(self):
        with TemporaryDirectory() as td:
            a=Path(td)/'a';b=Path(td)/'b';proof=r.export(a);r.export(b)
            self.assertFalse(proof['nodeIssuedOrMounted'])
            self.assertFalse(proof['actualHostOcclusionClaimed'])
            hashes=[x['modelSHA256'] for x in proof['states']]
            self.assertEqual(hashes,['656a83613b6fdda2f50784256ded486b2db94d477ec785923c018e2bf5df20a0',
                'f68eea5811b294b03e4b63db864a551db06c4503fb73eaf8a1cbfd87c57c416f'])
            for p in a.rglob('*'):
                if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
            self.assertFalse(any(p.name=='pack.mcmeta' for p in a.rglob('*')))

if __name__=='__main__':unittest.main()
