import json
import os
from io import BytesIO
from PIL import Image
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from audit_native_pixel_coverage import audit
from export_native_pixel_studio import build, editorial_readback
from queue_native_pixel_legacy import report
from pixel_studio_seed import glyph
from pixel_studio_workshop_revision import ALTERNATIVES


class NarrativeCoverage(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_ART_LEGACY_CATALOG'),'exact historical archive catalog not supplied')
    def test_old_root_drop_queue_does_not_promote_evolutions_or_gear(self):
        m=report(Path(os.environ['ORIGINS_ART_LEGACY_CATALOG']))
        self.assertEqual(m['semanticItemCount'],283)
        self.assertEqual(m['gearRecordsExcluded'],12)
        self.assertEqual(m['groupCounts']['base-family-drop']['candidateCount'],90)
        self.assertEqual(m['groupCounts']['evolved-family-drop']['candidateCount'],137)
        self.assertTrue(all(not row['installed'] and not row['newStudyApproved'] for row in m['items']))
        self.assertFalse(m['automaticArtPromotion'])

    def test_study_bundle_is_deterministic_and_has_no_allocation_or_router(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            a,b=(root/n for n in ('first.zip','again.zip'))
            count=build(a)['studyCount']
            self.assertGreaterEqual(count,40)
            self.assertEqual(count,build(b)['studyCount'])
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(len([p for p in z.namelist() if p.startswith('sprites/')]),count)
                self.assertFalse(any(p.startswith(('assets/','data/')) or p=='pack.mcmeta' for p in z.namelist()))
                index=json.loads(z.read('Study-Index.json'))
                for chosen in ('frostpine_timber','wickglass_lantern','loom_bow_pull2'):
                    entry=index['items'][chosen]
                    alias='wickglass_lantern_clear_loop' if chosen=='wickglass_lantern' else chosen
                    _,_,grid,palette=next(s for s in ALTERNATIVES if s[0]==alias)
                    expected=glyph(tuple((0,y,r) for y,r in enumerate(grid) if r!='.'*16),palette)
                    self.assertEqual(Image.open(BytesIO(z.read(entry['file']))).tobytes(),expected.tobytes())
                self.assertFalse(index['clientRendered'])

    def test_readback_not_transferred_to_changed_pixels_or_general_art_approval(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)/'studies.zip'
            build(path)
            with ZipFile(path) as z:
                index=json.loads(z.read('Study-Index.json'))
                self.assertIs(index['automatedVisualApproval'],False)
                rows=index['items']
                self.assertEqual(rows['loom_bow_pull2']['firstRead']['state'],'recognized-in-sampled-slots')
                self.assertEqual(rows['stonefist_gauntlets']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['lullaby_microphone']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['wickglass_lantern']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['ashford_pick']['firstRead']['state'],'recognized-in-sampled-slots')
                self.assertEqual(rows['stormkeeper_shears']['firstRead']['state'],'recognized-in-sampled-slots')
                self.assertEqual(rows['reedlock_poultice']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['stormfern_wrap']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['blackglass_rivet']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['harmony_ribbon']['firstRead']['state'],'category-confusion')
                self.assertEqual(rows['rift_ring']['firstRead']['state'],'recognized-in-sampled-slots')
                self.assertEqual(rows['thermal_mantle']['firstRead']['state'],'split-recognition')
                self.assertEqual(rows['nightglass_visor']['firstRead']['state'],'recognized-in-sampled-slots')
                image=Image.open(BytesIO(z.read(rows['loom_bow_pull2']['file']))).convert('RGBA')
                image.putpixel((0,0),(1,2,3,255))
                self.assertEqual(editorial_readback('loom_bow_pull2',image)['state'],'unkeyed-in-this-bundle')

    def test_refuse_foreign_instead_of_guessing_missing_issuers(self):
        with TemporaryDirectory() as temp:
            p=Path(temp)/'not-reviewed.zip'
            p.write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError,'exact historical'):
                audit(p)

    @unittest.skipUnless(os.environ.get('ORIGINS_ART_ISSUER_SNAPSHOT'),'exact historical proof input not supplied')
    def test_issuer_subset_stays_distinct_from_mount_or_quality_approval(self):
        x=audit(Path(os.environ['ORIGINS_ART_ISSUER_SNAPSHOT']))
        self.assertEqual(x['literalHistoricalIssuerSubset'],13)
        self.assertEqual(x['issuedFlatOptionalSubset'],7)
        self.assertTrue(x['draftsForAllLiteralIssuers'])
        self.assertTrue(x['notACompleteRuntimeRegistry'])
        self.assertFalse(x['productionOrClientVerified'])
        self.assertEqual(x['separatePrivateRecipeOption']['cmd'],423245)
        toolkit=next(i for i in x['items'] if i['item']=='stillwing_repair_kit')
        self.assertFalse(toolkit['optionalFlatSpriteRoute'])


if __name__=='__main__':
    unittest.main()
