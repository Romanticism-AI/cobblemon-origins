import json,os,unittest
from fractions import Fraction as F
from pathlib import Path
from verify_stage33_egg_geometry import *

class CapstoneGeometry(unittest.TestCase):
    def test_exact_retained_contact_proof(self):
        data=Path(__file__).with_name('stage33-capstone-contact-geometry.json').read_bytes()
        self.assertEqual(digest(data),CONTACT_GEOMETRY_SHA)
        result=json.loads(data);self.assertEqual(result['contactCatalogSha256'],CONTACTS_SHA)
        self.assertFalse(result['eggModelInstalled']);self.assertFalse(result['guardianApproved']);self.assertFalse(result['activation'])
        self.assertEqual({r['site'] for r in result['rows']},set(CONTACTS))
        self.assertEqual(sum(r['positiveCentreRays'] for r in result['rows']),162)
        self.assertEqual({r['site']:r['reciprocalDryEdgesToEgress'] for r in result['rows']},
                         {'whiteout':[8,6],'thunderhead':[8,6],'ashencrown':[11,13]})
    def test_voxel_ray_obstruction(self):
        eye=(F(1,2),F(3,2),F(1,2));target=(F(5,2),F(3,2),F(1,2))
        t=(2,1,0);self.assertEqual(ray(eye,target,lambda p:'calcite' if p==t else 'air')[0],t)
        self.assertEqual(ray(eye,target,lambda p:'basalt' if p==(1,1,0) else 'calcite' if p==t else 'air')[0],(1,1,0))
    @unittest.skipUnless(os.getenv('ORIGINS_STAGE33_GUARDIAN'),'exact Stage33 native source not supplied')
    def test_exact_native_rebuild(self):
        rebuilt=canonical(verify(Path(os.environ['ORIGINS_STAGE33_GUARDIAN'])))+b'\n'
        self.assertEqual(rebuilt,Path(__file__).with_name('stage33-capstone-contact-geometry.json').read_bytes())
if __name__=='__main__':unittest.main()
