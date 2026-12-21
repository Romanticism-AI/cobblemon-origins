import json,os,unittest
from pathlib import Path
from build_level36_solo_fallback_scope import *
PIN='75438fd327617c13a03a3c5df3690cd84c4eb18b2bacee9be14c6e24bdc53199'
class SoloFallback(unittest.TestCase):
    def setUp(self):
        path=Path(__file__).with_name('level36-stock-solo-fallback-31db.json');raw=path.read_bytes();self.assertEqual(sha(raw),PIN);self.raw=raw;self.doc=json.loads(raw)
    def test_all_five_exact_witness_routes(self):
        self.assertEqual(tuple(r['site'] for r in self.doc['sites']),SITES)
        self.assertFalse(self.doc['activation']);self.assertFalse(self.doc['stagePacksetAuthority'])
        counts=[]
        for r in self.doc['sites']:
            w={tuple(p[:3]):p[3] for p in r['witnesses']};g=tuple(r['guardian']);p=tuple(r['player'])
            blocked=body(g)|RESERVED.get(r['site'],set());self.assertTrue(all(dry(w.get,c) for c in body(g)))
            self.assertEqual(r['canonicalPartyMinimum'],1);self.assertFalse(r['canonicalEgg']);self.assertFalse(r['guardianSpeciesApproved'])
            for label,key in [('retreatToCombine','combine'),('retreatToReturn','returnAnchor')]:
                path=list(map(tuple,r['routes'][label]));self.assertEqual(path[0],p);self.assertEqual(path[-1],tuple(r[key]))
                steps(w.get,path,blocked)
                if label=='retreatToReturn':counts.append(len(path)-1)
                c=path[-1];missing=dict(w);missing.pop((c[0],c[1]-1,c[2]))
                with self.assertRaises(ValueError):steps(missing.get,path,blocked)
            self.assertTrue(all(w[tuple(c)]==AIR for c in r['ray']))
        self.assertEqual(counts,[80,120,77,17,119])
        self.assertEqual(len(self.doc['sites'][-1]['regionSha256']),2)
        self.assertEqual(sum(len(r['witnesses']) for r in self.doc['sites']),2015)
    def test_independent_fixture_edges(self):
        cells={}
        for x,y,z in ((0,0,0),(1,1,0)):
            cells[x,y-1,z]='minecraft:stone_bricks'
            for h in (0,1,2):cells[x,y+h,z]=AIR
        cells[0,3,0]=AIR
        steps(cells.get,[(0,0,0),(1,1,0)],set())
        cells[0,3,0]='minecraft:stone'
        with self.assertRaises(ValueError):steps(cells.get,[(0,0,0),(1,1,0)],set())
        with self.assertRaises(ValueError):steps(cells.get,[(0,0,0),(1,1,0)],{(1,1,0)})
    @unittest.skipUnless(os.getenv('ORIGINS_SYMMETRIC_FULL_31DB'),'exact physical archive not supplied')
    def test_actual_archive_rebuild(self):
        data=build(Path(os.environ['ORIGINS_SYMMETRIC_FULL_31DB']))
        self.assertEqual((json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode(),self.raw)
if __name__=='__main__':unittest.main()
