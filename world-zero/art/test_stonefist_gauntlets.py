"""Offline approval, namespace, UV, and silhouette tests; no mounting or client."""
import json,os,unittest
from base64 import b64decode
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from stonefist_gauntlets import *

class Stonefist(unittest.TestCase):
    def test_approval_and_historical_contract(self):
        approve(*[Path(os.environ[n]) for n in ('STONEFIST_CATALOG','STONEFIST_ARCHIVE','STONEFIST_OLD')])
        with TemporaryDirectory() as d:
            p=Path(d)/'bad';p.write_bytes(b'{}')
            with self.assertRaises(ValueError):
                approve(p,Path(os.environ['STONEFIST_ARCHIVE']),Path(os.environ['STONEFIST_OLD']))

    def test_editable_pinned_native_geometry_and_pose(self):
        assets=data();j=assets[M];bb=assets['Editable/Stonefist-Gauntlets-Held.bbmodel']
        self.assertEqual(len(j['elements']),27)
        self.assertEqual(bb['display'],j['display'])
        self.assertEqual(b64decode(bb['textures'][0]['source'].split(',',1)[1]),assets[T])
        parents=[v for group in bb['outliner'] for v in group['children']]
        self.assertEqual(len(set(parents)),27)
        self.assertEqual(set(parents),{e['uuid'] for e in bb['elements']})
        for a,b in zip(j['elements'],bb['elements'],strict=True):
            self.assertEqual((a['from'],a['to']),(b['from'],b['to']))
            self.assertTrue(all(0<=l<h<=16 for l,h in zip(a['from'],a['to'])))
            for face in FACES:
                native=a['faces'][face];editable=b['faces'][face]
                self.assertEqual(native['texture'],'#atlas')
                self.assertEqual(editable['texture'],0)
                self.assertEqual([n*4 for n in native['uv']],editable['uv'])
                self.assertTrue(all(0<=v<=64 for v in editable['uv']))
        self.assertEqual(assets['Editable/Stonefist-Gauntlets-Pair.bbmodel']['name'],
                         'Stonefist Gauntlets / pair display - do not export as held alias')
        self.assertEqual(len(assets['Editable/Stonefist-Gauntlets-Pair.bbmodel']['elements']),54)

    def test_compressed_unified_held_shape_no_coplanar_faces(self):
        connect=defaultdict(set)
        for (a,_,_,p,q),(b,_,_,r,s) in combinations(P,2):
            if all(min(v,w)>max(i,j) for i,v,j,w in zip(p,q,r,s)):
                connect[a].add(b);connect[b].add(a)
            for j in range(3):
                shared_plane=any(x==y for x in (p[j],q[j]) for y in (r[j],s[j]))
                overlapping_face=all(min(q[k],s[k])>max(p[k],r[k]) for k in range(3) if k!=j)
                self.assertFalse(shared_plane and overlapping_face,(a,b,j))
        known={P[0][0]};todo=[P[0][0]]
        while todo:
            for name in connect[todo.pop()]-known:
                known.add(name);todo.append(name)
        self.assertEqual(len(known),27)
        self.assertGreater(max(q[1] for _,g,_,_,q in P if g=='Stonefall ridges')-
                           min(q[1] for _,g,_,_,q in P if g=='Stonefall ridges'),4)

    def test_pixel_sizes_and_namespace_only(self):
        assets=data()
        im=Image.open(BytesIO(assets[I]))
        self.assertEqual((im.size,im.mode),((32,32),'RGBA'))
        self.assertTrue(all(a in (0,255) for a in im.tobytes()[3::4]))
        px16=im.resize((16,16),Image.Resampling.NEAREST)
        raw=px16.tobytes()
        visible=[tuple(raw[i:i+4]) for i in range(0,len(raw),4) if raw[i+3]]
        self.assertTrue(102<=len(visible)<=170)
        self.assertTrue(any(r>175 and g>145 and b>120 for r,g,b,_ in visible))
        self.assertTrue(any(r>125 and b<92 and r-b>52 for r,g,b,_ in visible))
        self.assertEqual(assets[M]['textures']['atlas'],REF+'_rpg_atlas')
        self.assertEqual(assets[R+'/models/signature/'+K+'_icon.json']['textures']['layer0'],REF+'_rpg_icon')
        self.assertTrue(all(p.startswith(('assets/origins_rpg/','Editable/')) for p in assets))
        self.assertFalse(any('pack.mcmeta' in p or 'assets/minecraft' in p or 'overrides' in str(v) for p,v in assets.items()))

    def test_deterministic_safe_zip(self):
        paths=[Path(os.environ[n]) for n in ('STONEFIST_CATALOG','STONEFIST_ARCHIVE','STONEFIST_OLD')]
        with TemporaryDirectory() as d:
            out=[Path(d)/f'{i}.zip' for i in range(2)]
            for p in out:export(*paths,p)
            self.assertEqual(out[0].read_bytes(),out[1].read_bytes())
            with ZipFile(out[0]) as z:
                proof=json.loads(z.read('Art-Candidate-Proof.json'))
                self.assertEqual((proof['historicalCMD'],proof['historicalNextFallback']),(423200,423201))
                self.assertFalse(proof['automaticMount'] or proof['currentGameplayIssuanceVerified'])
                self.assertTrue(all(not p.startswith(('data/','assets/minecraft/')) for p in z.namelist()))

if __name__=='__main__':unittest.main()
