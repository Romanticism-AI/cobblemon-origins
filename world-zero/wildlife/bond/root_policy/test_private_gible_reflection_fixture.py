import unittest
from io import BytesIO
from zipfile import ZipFile
from build_private_gible_reflection_fixture import build,verify,FILES
class GibleFixture(unittest.TestCase):
    def test_exact_data_only_no_tags(self):
        a=build();self.assertEqual(a,build());self.assertEqual(verify(a),'67d4a83c5f15fe3e61145e442224f8e20075d218c6f2991b576f80fb0f25a0dc')
        with ZipFile(BytesIO(a)) as z:self.assertEqual(set(z.namelist()),{'pack.mcmeta','data/origins_private/damage_type/gible_rough_skin.json'});self.assertFalse(any('/tags/' in m for m in z.namelist()))
        self.assertEqual(len(FILES),2)
if __name__=='__main__':unittest.main()
