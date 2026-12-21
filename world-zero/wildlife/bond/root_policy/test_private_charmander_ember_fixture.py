import unittest
from io import BytesIO
from zipfile import ZipFile
from build_private_charmander_ember_fixture import build,verify,FILES
class CharmanderFixture(unittest.TestCase):
    def test_exact_data_only_no_tags(self):
        a=build();self.assertEqual(a,build());self.assertEqual(verify(a),'46ec7253683167c78fadf067b0ad795e440ea0248acdf506634a068bc25ffea8')
        with ZipFile(BytesIO(a)) as z:self.assertEqual(set(z.namelist()),{'pack.mcmeta','data/origins_private/damage_type/charmander_ember_tick.json'});self.assertFalse(any('/tags/' in m for m in z.namelist()))
        self.assertEqual(len(FILES),2)
if __name__=='__main__':unittest.main()
