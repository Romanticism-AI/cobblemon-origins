"""Hand-laid substrate containment and preserved court floor controls."""
import unittest

from emberwell_firecourt import layout

class EmberwellFirecourt(unittest.TestCase):
    def test_unanchored_firecourt_rejected(self):
        with self.assertRaisesRegex(ValueError,'Loose stone'):
            layout({})

    def test_existing_floor_and_clear_end_of_runner_preserved(self):
        old={(x,y,z):'minecraft:basalt' for x in range(-920,-881) for y in range(95,104)
             for z in range(671,692)}
        new,styles,contacts=layout(old)
        self.assertGreater(contacts,50)
        self.assertFalse(set(new)&set(old))
        self.assertEqual(sum(styles.values()),len(new))
        self.assertTrue(all((x,y,691) not in new for x in range(-898,-893) for y in range(104,107)))
        self.assertEqual(new[-896,106,692],'minecraft:polished_tuff')

if __name__=='__main__':unittest.main()
