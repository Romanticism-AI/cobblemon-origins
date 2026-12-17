"""Read the sidecar's witness constants and verify the actual exported canonical tiles."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unittest
import zipfile
import zlib

NATIVE = Path(__file__).resolve().parent
sys.path.insert(0, str(NATIVE.parents[1] / 'platform'))
from offline_anvil import parse_chunk  # noqa: E402


class GuardianPhysicalWitness(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_REEDGLASS_REVIEW'), 'requires rebuilt reviewed source and native archive')
    def test_canonical_pins_and_exported_witnesses(self):
        root = Path(os.environ['ORIGINS_REEDGLASS_REVIEW'])
        source = (NATIVE / 'FabricGuardianMod.java').read_text()
        geometry = (root / 'Reedglass-Sluice-L3-Sparse-Job.json').read_bytes()
        evidence = (root / 'Reedglass-Sluice-L3-Proof.json').read_bytes()
        for blob in (geometry, evidence):
            self.assertIn(hashlib.sha256(blob).hexdigest(), source)
        constants = [(int(x), int(y), int(z), mat) for x, y, z, mat in re.findall(
            r'new Pad\((\d+),(\d+),(\d+),"minecraft:([a-z_]+)"\)', source)]
        self.assertCountEqual([list(p[:3]) for p in constants],
                              [json.loads(evidence)['anchors'][n] for n in ('guardian', 'return', 'combine')])
        authored = {(16*c['cx']+x, y, 16*c['cz']+z):'minecraft:'+name
                    for c in json.loads(geometry)['chunks'] for x,z,a,b,name in c['columns']
                    for y in range(a,b+1)}
        with zipfile.ZipFile(os.environ['ORIGINS_REEDGLASS_REGION_ZIP']) as archive:
            decoded = {}

            def exact_cell(x, y, z, expected):
                cx, cz = x//16, z//16
                if (cx, cz) not in decoded:
                    region = archive.read(f'region/r.{cx//32}.{cz//32}.mca')
                    i = 4*((cx%32)+32*(cz%32))
                    sector = int.from_bytes(region[i:i+3], 'big')
                    self.assertGreaterEqual(sector,2)
                    offset = 4096*sector
                    length = int.from_bytes(region[offset:offset+4],'big')
                    self.assertEqual(region[offset+4],2)
                    decoded[cx, cz] = parse_chunk(zlib.decompress(region[offset+5:offset+4+length]), cx, cz)
                self.assertEqual(expected, authored.get((x,y,z),'minecraft:air'))
                self.assertEqual(expected, decoded[cx,cz].get((x%16,y,z%16),'minecraft:air'))

            for x, y, z, mat in constants:
                with self.subTest(feet=(x,y,z)):
                    exact_cell(x,y-1,z,'minecraft:'+mat)
                    exact_cell(x,y,z,'minecraft:air')
                    exact_cell(x,y+1,z,'minecraft:air')

            self.assertEqual(json.loads(evidence)['flood_datum']['lamp'],[1551,72,670])
            exact_cell(1551,72,670,'minecraft:sea_lantern')
            exact_cell(1549,75,670,'minecraft:copper_block')
            for x in (1552,1551,1550,1548,1545):
                exact_cell(x,68,671,'minecraft:cyan_terracotta')
                for z in (671,672,673):
                    exact_cell(x,69,z,'minecraft:air')
                    exact_cell(x,70,z,'minecraft:air')



if __name__=='__main__':
    unittest.main()
