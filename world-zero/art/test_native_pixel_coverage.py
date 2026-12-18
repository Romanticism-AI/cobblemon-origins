import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from audit_native_pixel_coverage import audit
from export_native_pixel_studio import build


class NarrativeCoverage(unittest.TestCase):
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
