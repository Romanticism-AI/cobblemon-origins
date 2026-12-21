import unittest
from io import BytesIO
from zipfile import ZipFile
from build_private_spike_volley_fixture import build,verify,FILES,TYPE
class FixtureTest(unittest.TestCase):
    def test_exact_additive_only(self):
        raw=build();self.assertEqual(raw,build())
        self.assertEqual(len(verify(raw)),64)
        with ZipFile(BytesIO(raw)) as z:
            self.assertEqual(set(z.namelist()),set(FILES))
            self.assertEqual(FILES['data/minecraft/tags/damage_type/bypasses_cooldown.json'],{'replace':False,'values':[TYPE]})
            self.assertFalse(any('function/' in n or 'bypasses_armor' in n or 'bypasses_invulnerability' in n or 'bypasses_effects' in n for n in z.namelist()))
    def test_foreign_member_refused(self):
        buffer=BytesIO(build())
        with ZipFile(buffer,'a') as z:z.writestr('data/minecraft/tags/damage_type/bypasses_armor.json','{}')
        with self.assertRaises(ValueError):verify(buffer.getvalue())
if __name__=='__main__':unittest.main()
