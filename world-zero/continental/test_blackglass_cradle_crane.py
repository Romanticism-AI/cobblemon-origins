"""Adversarial tests on the exact archived Blackglass native room."""
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from blackglass_cradle_crane import APPROACH,REGION,RC,STANDS,check,design,eye,first,read


@unittest.skipUnless(os.getenv('BLACKGLASS_NATIVE_TEST'), 'Requires the exact offline review inputs')
class NativeBlackglass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=Path(os.environ['BLACKGLASS_NATIVE_TEST'])
        with ZipFile(folder/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip') as z:
            _,a=read(z.read(REGION),RC)
            _,b=read(z.read(APPROACH),(-3,4))
        target=folder/'terrain'/'dungeons'/'blackglass'
        cls.old=a|b
        cls.r=json.loads((target/'Blackglass-Hoist-L6-Proof.json').read_text())
        j=json.loads((target/'Blackglass-Hoist-L6-Sparse-Job.json').read_text())
        # Existing room envelope: all native adjoining relief remains in
        # the movement proof, but blocked-front escape is restricted to the Job.
        from gzip import decompress
        import sparse_world as sparse
        from blackglass_cradle_crane import MASK,digest,pinned
        raw=decompress(pinned((folder/'terrain'/'continent'/'Continental-Masks.json.gz').read_bytes(),MASK))
        _,chunks=sparse.parse_job(j,digest(raw),sparse.parse_masks(json.loads(raw)))
        cls.cols={(c.cx*16+x,c.cz*16+z) for c in chunks for x,_,z in c.cells}

    def test_two_region_routes_are_identical(self):
        p=check(self.old,design(self.old),self.r,self.cols)
        self.assertEqual(59096,p['oldStances'])
        self.assertEqual([154,134,33,46,19],p['signedSamples'])
        self.assertEqual(dict(anchor_gallery=53,counterweight=97,hoist_cradle=113),
                         p['sealedMainRetreatToReturnMouth'])

    def test_blocked_sample_fails_closed(self):
        with self.assertRaisesRegex(ValueError,'signed stance'):
            check(self.old,design(self.old)|{STANDS['clinker'][0]:'basalt'},self.r,self.cols)

    def test_clipped_return_fails_closed(self):
        path=self.r['return_route']
        p=tuple(path[len(path)//2])
        with self.assertRaisesRegex(ValueError,'signed stance'):
            check(self.old,design(self.old)|{p:'basalt'},self.r,self.cols)

    def test_missing_native_roof_mount_refused(self):
        old=dict(self.old)
        del old[-1196,99,1997]
        with self.assertRaisesRegex(ValueError,'native roof'):
            design(old)

    def test_changed_sample_material_fails_even_with_identical_walk(self):
        old=dict(self.old)
        x,y,z=STANDS['tuff'][0]
        old[x,y-1,z]='basalt'
        with self.assertRaisesRegex(ValueError,'physical counterweight support'):
            check(old,design(old),self.r,self.cols)

    def test_fixture_first_hit_is_a_native_surface(self):
        x,y,z=STANDS['weigh'][0]
        self.assertEqual((x,y-1,z),first(self.old,eye((x,y,z)),(x+.5,y-.1,z+.5)))


if __name__=='__main__':
    unittest.main()
