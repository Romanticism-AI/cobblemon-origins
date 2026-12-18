"""Pin the two published protocol exports without making safety policy optional."""
from hashlib import sha256
import unittest

from build_private_rehearsal_save import LIFECYCLE_NOTE, protocol_bytes


class ProtocolExport(unittest.TestCase):
    def test_only_repository_lifecycle_note_differs(self):
        canonical = protocol_bytes()
        integrated = protocol_bytes(include_lifecycle_note=True)
        self.assertEqual(integrated.replace(LIFECYCLE_NOTE,b'',1),canonical)
        self.assertEqual(sha256(canonical).hexdigest(),
                         'fd73f78fed5c50336e9fff60584991419e471d4530f55ed033362babc369abdd')
        self.assertEqual(sha256(integrated).hexdigest(),
                         '7409302e683488715088ea51a90d23fb8e8708ccca1a451e69aabe3fabfd95b0')

if __name__=='__main__':
    unittest.main()
