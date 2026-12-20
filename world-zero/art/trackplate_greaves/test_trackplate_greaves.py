from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from export_trackplate_greaves import compile_assets

class Trackplate(unittest.TestCase):
    def test_open_gaiters_and_exact_pixels_uv(self):
        src=json.loads(Path(__file__).with_name('trackplate_greaves_source.json').read_text())
        a,b,tex,icon,proof=compile_assets(src)
        self.assertEqual(proof['componentCuboidCounts'],[26,26])
        self.assertEqual((proof['openCuffWitnessPoints'],proof['openHeelWitnessPoints']),(54,54))
        self.assertEqual(sha256(tex.tobytes()).hexdigest(),'402569db667ef62074415181f7d196911cedd9d90b04036e47e40ded4e9195eb')
        self.assertEqual(sha256(icon.tobytes()).hexdigest(),'9a9fca3b3ee67ae6cd6237f17fae8f8f77dd25d9c2c38d943e9e5b1c84859eba')
        for x,y in zip(a['elements'],b['elements'],strict=True):
            for side,face in x['faces'].items(): self.assertEqual(face['uv'],[i/4 for i in y['faces'][side]['uv']])
        self.assertFalse(proof['wearableArmorGeometry'] or proof['mounted'])
        broken=deepcopy(src);broken['parts'][0][5]=30
        with self.assertRaises(ValueError):compile_assets(broken)
if __name__=='__main__':unittest.main()
