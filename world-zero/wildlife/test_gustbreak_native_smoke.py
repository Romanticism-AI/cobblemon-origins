import re
import unittest
from gustbreak_native_smoke import ticket_pattern


class Ticket(unittest.TestCase):
    def test_verbatim_v1_and_v3_mojang_stdout(self):
        observed={
            (2287,-831): b'Marked 4 chunks in minecraft:overworld from [142, -53] to [143, -52] to be force loaded',
            (2349,-836): b'Marked chunk [146, -53] in minecraft:overworld to be force loaded',
        }
        for at,line in observed.items():
            self.assertIsNotNone(re.fullmatch(ticket_pattern(*at),line))
            self.assertIsNone(re.fullmatch(ticket_pattern(at[0]+16,at[1]),line))
            self.assertIsNone(re.fullmatch(ticket_pattern(*at),line.replace(b'overworld',b'the_nether')))


if __name__=='__main__':unittest.main()
