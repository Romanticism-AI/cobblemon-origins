import hashlib
import json
from pathlib import Path
import unittest
from verify_guardian_multi_arena import LAYOUT,MANIFEST

FILE=Path(__file__).with_name('guardian_multi_arenas.json')
PIN='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
class ArenaTests(unittest.TestCase):
    def test_exact_eight_existing_geometry(self):
        raw=FILE.read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),PIN)
        data=json.loads(raw);self.assertEqual(data['manifestSha256'],MANIFEST)
        self.assertFalse(data['activation']);self.assertFalse(data['nativeInstalled']);self.assertFalse(data['visualApproval'])
        self.assertEqual({row['site'] for row in data['rows']},set(LAYOUT))
        for row in data['rows']:
            with self.subTest(site=row['site']):
                g,s,p,q,c,pin=LAYOUT[row['site']]
                self.assertEqual(row['regionSha256'],pin)
                self.assertEqual([tuple(row[k]) for k in ('guardian','support','first','second','combine')],[g,s,p,q,c])
                samples={tuple(x[:3]):x[3] for x in row['witnesses']}
                self.assertEqual(len(samples),len(row['witnesses']))
                def body(cell):return {(cell[0]+dx,cell[1],cell[2]+dz) for dx in (-1,0,1) for dz in (-1,0,1)}
                blocked=body(g)|body(s);self.assertEqual(len(blocked),18)
                for player,path in zip((p,q),row['retreats']):
                    self.assertEqual((tuple(path[0]),tuple(path[-1])),(player,c))
                    self.assertFalse(blocked&set(map(tuple,path)))
                    for a,b in zip(path,path[1:]):
                        self.assertEqual(abs(a[0]-b[0])+abs(a[2]-b[2]),1)
                        self.assertEqual(a[1],b[1])
                self.assertEqual(len(row['rays']),4)
                for ray in row['rays']:
                    self.assertTrue(ray)
                    self.assertTrue(all(samples[tuple(cell)]=='minecraft:air' for cell in ray))
if __name__=='__main__':unittest.main()
