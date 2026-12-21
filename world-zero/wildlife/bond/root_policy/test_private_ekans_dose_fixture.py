import unittest
from io import BytesIO
from zipfile import ZipFile
from build_private_ekans_dose_fixture import build,verify,FILES
class EkansFixture(unittest.TestCase):
    def test_exact_data_only_no_tags(self):
        a=build();self.assertEqual(a,build());self.assertEqual(verify(a),'582c76373e77ad7e3cd9b00f4b4f194327e0e7334bb48ed06a016823c2bc6c0d')
        with ZipFile(BytesIO(a)) as z:self.assertEqual(set(z.namelist()),{'pack.mcmeta','data/origins_private/damage_type/ekans_needle_dose.json'});self.assertFalse(any('/tags/' in m for m in z.namelist()))
        self.assertEqual(len(FILES),2)
if __name__=='__main__':unittest.main()
