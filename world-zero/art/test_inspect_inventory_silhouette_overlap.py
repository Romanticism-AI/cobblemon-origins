from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from export_native_pixel_studio import build
from inspect_inventory_silhouette_overlap import inspect, near_overlap, alpha_mask
from pixel_studio_drops import DROP_STUDIES
from pixel_studio_prep import PREP_STUDIES
from pixel_studio_seed import STUDIES,glyph
from io import BytesIO


class NativeOverlapChecks(unittest.TestCase):
    def test_translation_is_bounded_without_scaling_or_cropping(self):
        a={(1,1),(1,2),(1,3),(2,3)}
        b={(x+2,y-1) for x,y in a}
        self.assertEqual(near_overlap(a,b),(1.,(-2,1)))
        self.assertLess(near_overlap(a,{(x+4,y) for x,y in a})[0],1.)
        self.assertLess(near_overlap(a,{(x*2,y*2) for x,y in a})[0],1.)
        self.assertEqual(near_overlap({(1,1)},{(8,8)})[0],0.)

    def test_source_only_census_is_a_heuristic_not_automatic_approval(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'studies.zip'
            expected=build(path)['studyCount']
            proof=inspect(path,4,.85)
            self.assertEqual(proof['comparedStudies'],expected)
            self.assertTrue(proof['measuresTransparentCutoutOnly'])
            self.assertFalse(proof['kindOrArtApprovalInferred'])
            self.assertLessEqual(len(proof['shortlist']),4)

    def test_explicit_revised_pairs_do_not_restore_the_confusable_cutouts(self):
        data={row[0]:row[2:4] for row in (*STUDIES,*DROP_STUDIES,*PREP_STUDIES)}
        def mask(key):
            stream=BytesIO()
            glyph(*data[key]).save(stream,format='PNG')
            return alpha_mask(stream.getvalue())
        for a,b in (('squirtle_hull','trail_cake'),('cuero_tratado_i','tejido_i'),('coal_ember','copper')):
            with self.subTest(a=a,b=b):
                self.assertLess(near_overlap(mask(a),mask(b))[0],.78)

    def test_reject_installable_resource_pack(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'pack.zip'
            with ZipFile(path,'w') as z:
                z.writestr('pack.mcmeta','{}')
            with self.assertRaisesRegex(ValueError,'non-installable'):
                inspect(path)


if __name__=='__main__':
    unittest.main()
