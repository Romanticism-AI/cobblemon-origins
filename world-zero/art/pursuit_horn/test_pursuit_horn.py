from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from export_pursuit_horn import compile_source
from export_pursuit_horn_java import compile_assets

ROOT=Path(__file__).resolve().parent
SPRITE='1506a6363c70ffc211d30ae4e7c20108b5c33ab02e40f7338983b43135dee82b'

class PursuitHorn(unittest.TestCase):
    def setUp(self):
        self.mesh=json.loads((ROOT/'pursuit_horn_source.json').read_text())
        self.java=json.loads((ROOT/'pursuit_horn_java_source.json').read_text())
    def test_mesh_manifest_and_shared_sprite(self):
        bb,tex,art,checks,_=compile_source(self.mesh)
        g,j,ja,icon,p=compile_assets(self.java)
        self.assertEqual(bb['meta']['model_format'],'free')
        self.assertEqual(j['meta']['model_format'],'java_block')
        self.assertEqual([(c['vertices'],c['quads'],c['manifoldEdges']) for c in checks],[(208,208,416),(60,60,120)])
        self.assertEqual(sha256(art.tobytes()).hexdigest(),SPRITE)
        self.assertEqual(sha256(icon.tobytes()).hexdigest(),SPRITE)
        self.assertEqual(p['connectedCuboids'],41)
        self.assertEqual(p['clearBellWitnessPoints'],36)
        self.assertFalse(p['hasContinuousBore'] or p['mounted'] or p['gameIssued'])
    def test_java_editable_matches_exact_texture_uv(self):
        g,j,tex,icon,p=compile_assets(self.java)
        self.assertEqual(len(g['elements']),len(j['elements']))
        for a,b in zip(g['elements'],j['elements'],strict=True):
            self.assertEqual(a['from'],b['from']);self.assertEqual(a['to'],b['to'])
            for side,face in a['faces'].items():
                self.assertEqual(face['uv'],[x/4 for x in b['faces'][side]['uv']])
        self.assertEqual(sha256(tex.tobytes()).hexdigest(),'2c1d9b73d69ae902b88823f5f95aeae7daab52b3549c0a30c80618bb7443e871')
        broken=deepcopy(self.java);broken['parts'][0][5]=30
        with self.assertRaises(ValueError):compile_assets(broken)
if __name__=='__main__':unittest.main()
