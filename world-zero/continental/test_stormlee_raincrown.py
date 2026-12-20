"""Grounded shelter and central sky-slot controls."""
import unittest

from stormlee_raincrown import build_shape

class StormleeRaincrown(unittest.TestCase):
    def test_fake_unrooted_weather_shed_rejected(self):
        with self.assertRaisesRegex(ValueError,'floats'):
            build_shape({})

    def test_held_gallery_slot_and_original_sanctuary_fabric(self):
        old={(x,y,z):'minecraft:basalt' for x in range(657,694) for y in range(68,79)
             for z in (274,275,276,277,278,279,280)}
        delta,families,contacts=build_shape(old)
        self.assertFalse(delta.keys()&old.keys())
        self.assertGreater(contacts,40)
        self.assertEqual(sum(families.values()),len(delta))
        self.assertGreater(families['real split runoff roof'],100)
        self.assertTrue(all((x,y,273) not in delta for x in (671,672,673) for y in (89,90,91)))
        self.assertTrue(all(x>656 and z<=284 for x,y,z in delta))

if __name__=='__main__':unittest.main()
