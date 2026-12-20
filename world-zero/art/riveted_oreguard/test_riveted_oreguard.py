from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from export_riveted_oreguard import compile_assets

class Oreguard(unittest.TestCase):
    def test_exact_mesh_uv_and_manual_sprite(self):
        source=json.loads(Path(__file__).with_name('riveted_oreguard_source.json').read_text())
        game,edit,atlas,icon,proof=compile_assets(source)
        self.assertEqual(proof['connectedCuboids'],52)
        self.assertEqual((proof['openNeckPoints'],proof['hollowTorsoPoints']),(27,27))
        self.assertEqual(sha256(atlas.tobytes()).hexdigest(),'bee48ad20faf75bd1a840ba9a704fda5c253783fd57480e704709c1f02e15b11')
        self.assertEqual(sha256(icon.tobytes()).hexdigest(),'812964585839c61ab5466b266122fd2d8602b445f7bb6084d5b50f3d1c3f2ce3')
        for a,b in zip(game['elements'],edit['elements'],strict=True):
            for k,v in a['faces'].items():self.assertEqual(v['uv'],[x/4 for x in b['faces'][k]['uv']])
        self.assertFalse(proof['wearableArmorGeometry'] or proof['mounted'])
        broken=deepcopy(source);broken['parts'][0][5]=30
        with self.assertRaises(ValueError):compile_assets(broken)
if __name__=='__main__':unittest.main()
