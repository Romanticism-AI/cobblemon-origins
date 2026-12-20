"""Actual private expansion regression; no Minecraft server is required."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from thunderhead_lee_catchment import REG, h, build, neighbors, paths, route, footing
from compare_landscape_routes import report_for

FIXTURE=None
PRIOR='385b41292adcb2b67ef59820ed43ebdab722e02416ce11af2d8989ace12376e9'


class Catchment(unittest.TestCase):
    def test_footing_headroom_and_stair_limits(self):
        floors={(0,0):62,(1,0):63,(2,0):65,(0,1):62}
        self.assertEqual(set(neighbors((0,0))),{(-1,0),(1,0),(0,-1),(0,1)})
        walk=footing({(0,64,1):'spruce_log',(1,64,0):'fern'},floors)
        self.assertEqual(set(paths(walk,(0,0))),{(0,0),(1,0)})
        self.assertEqual(route(paths(walk,(0,0)),(1,0)),[(0,0),(1,0)])
        self.assertEqual(set(paths(footing({(1,65,0):'spruce_leaves'},floors),(0,0))),{(0,0),(0,1)})

    def test_refuses_mismatched_native_source_before_creating_output(self):
        with TemporaryDirectory() as work:
            p=Path(work);base=p/'forged.zip';base.write_bytes(b'not the exact comparison')
            with self.assertRaisesRegex(ValueError,'wrong exact parent'):
                build(base,p/'missing',p/'result.zip',p/'receipt.json')
            self.assertFalse((p/'result.zip').exists())

    def test_exact_tree_catchment_and_campaign(self):
        if FIXTURE is None:self.skipTest('Provide the exact comparative geometry, mask and checked receipt for full replay')
        f=FIXTURE
        approved=json.loads(f.receipt.read_text())
        self.assertEqual(h(f.routes.read_bytes()),PRIOR)
        prior=json.loads(f.routes.read_text())
        with TemporaryDirectory() as work:
            p=Path(work);archive=p/'terrain.zip'
            actual=build(f.geometry,f.mask,archive,p/'proof.json')
            for k,v in actual.items():self.assertEqual(v,approved[k],k)
            self.assertEqual(h(archive.read_bytes()),approved['archive'])
            with ZipFile(archive) as a,ZipFile(f.geometry) as b:
                r=json.loads(a.read('geometry-receipt.json'))
                self.assertEqual(42,len(r['regions']))
                self.assertEqual([n for n in sorted(r['regions']) if a.read(n)!=b.read(n)],[REG])
                self.assertEqual(h(a.read(REG)),r['regions'][REG]['sha256'])
                self.assertFalse(r['composition']['runtimeVerified'])
            waypoints,progress=report_for(archive,actual['archive'],{'waypoints':prior['candidateWaypoints']})
            self.assertEqual(len(waypoints),21)
            change=[dict(name=a['name'],realm=a['realm'],old=a['steps_from_sanctuary'],new=b['steps_from_sanctuary'])
                    for a,b in zip(prior['candidateWaypoints'],waypoints,strict=True) if a!=b]
            self.assertEqual(change,approved['campaign']['changes'])
            self.assertEqual(json.loads(json.dumps(progress)),approved['campaign']['milestones'])
            self.assertTrue(all(row['realm']=='zapdos' for row in change))
            self.assertFalse(actual['fluids'] or actual['population'] or actual['resourcePlacements'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('geometry','mask','routes','receipt'):p.add_argument('--'+k,type=Path)
    FIXTURE,remaining=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('supply all four exact replay inputs')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*remaining])
