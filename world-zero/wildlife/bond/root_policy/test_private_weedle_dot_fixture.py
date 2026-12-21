import unittest
from io import BytesIO
from zipfile import ZipFile
from build_private_weedle_dot_fixture import build,verify,FILES
class WeedleFixture(unittest.TestCase):
    def test_exact_data_only_no_tags(self):
        a=build();self.assertEqual(a,build());self.assertEqual(verify(a),'012534a211ca0c114b8e24012b125e44dd58fbecda2002c4778508de18ea85fa')
        with ZipFile(BytesIO(a)) as z:self.assertEqual(set(z.namelist()),{'pack.mcmeta','data/origins_private/damage_type/weedle_split_dose.json'});self.assertFalse(any('/tags/' in m for m in z.namelist()))
        self.assertEqual(len(FILES),2)
if __name__=='__main__':unittest.main()
