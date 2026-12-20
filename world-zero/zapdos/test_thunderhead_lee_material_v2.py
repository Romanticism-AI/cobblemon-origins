"""Review-only optional terrain variant; complete replay needs the exact inputs."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from thunderhead_lee_material_v2 import build, field, V1
from thunderhead_lee_catchment import h, REG
from compare_landscape_routes import report_for

FIXTURE=None
PRIOR='385b41292adcb2b67ef59820ed43ebdab722e02416ce11af2d8989ace12376e9'


class Erosion(unittest.TestCase):
    def test_erosion_core_is_lower_than_shelf_and_rib_is_local(self):
        self.assertLess(field(2300,-262)[-1],field(2265,-262)[-1])
        self.assertGreater(field(2273,-317)[3],field(2333,-317)[3])

    def test_refusal_does_not_create_output(self):
        with TemporaryDirectory() as work:
            p=Path(work);false=p/'false.zip';false.write_bytes(b'not the exact comparative terrain')
            with self.assertRaisesRegex(ValueError,'wrong exact V1'):
                build(false,false,p/'absent-mask',p/'result.zip',p/'receipt')
            self.assertFalse((p/'result.zip').exists())

    def test_rebuild_exact_variant_and_21_waypoints(self):
        if FIXTURE is None:self.skipTest('Needs the exact V1, Scoria, reserve mask, and receipts')
        f=FIXTURE
        approved=json.loads(f.receipt.read_text());old=json.loads(f.prior.read_text())
        self.assertEqual(h(f.prior.read_bytes()),PRIOR)
        self.assertEqual(h(f.v1path.read_bytes()),V1)
        with TemporaryDirectory() as work:
            p=Path(work);archive=p/'review.zip'
            result=build(f.base,f.v1path,f.mask,archive,p/'proof.json')
            # JSON turns the signed integer grade histogram keys into strings.
            for k,v in json.loads(json.dumps(result)).items():self.assertEqual(v,approved[k],k)
            self.assertEqual(h(f.v1path.read_bytes()),V1)
            self.assertEqual(h(archive.read_bytes()),approved['archive'])
            with ZipFile(archive) as a,ZipFile(f.v1path) as b:
                names=json.loads(a.read('geometry-receipt.json'))['regions']
                self.assertEqual((len(names),[n for n in names if a.read(n)!=b.read(n)]),(42,[REG]))
            actual,milestones=report_for(archive,approved['archive'],{'waypoints':old['candidateWaypoints']})
            changes=[(a['name'],a['steps_from_sanctuary'],b['steps_from_sanctuary'])
                     for a,b in zip(old['candidateWaypoints'],actual,strict=True) if a!=b]
            self.assertEqual(len(actual),21)
            self.assertEqual(json.loads(json.dumps(changes)),approved['campaign']['changesComparedToScoria'])
            self.assertEqual(json.loads(json.dumps(milestones)),approved['campaign']['milestones'])
            self.assertFalse(result['runtimeVerified'] or result['visualApproval'] or result['deploymentAuthorized'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','v1path','mask','prior','receipt'):p.add_argument('--'+k,type=Path)
    FIXTURE,rest=p.parse_known_args()
    if all(vars(FIXTURE).values()):pass
    elif any(vars(FIXTURE).values()):p.error('supply all five pinned replay inputs')
    else:FIXTURE=None
    unittest.main(argv=[__file__,*rest])
