"""Immutable existing native adjacent entrance pads matched to typed mirror."""
from pathlib import Path
from hashlib import sha256
import json
import unittest
HERE=Path(__file__).resolve().parent
PIN='fe06bf1e5f539f29045e4fd8037116c9a1274e3c46ea45b6d23406f622000c75'

class Contract(unittest.TestCase):
    def test_exact_review_only_geometry_mirror(self):
        raw=(HERE/'entrance_pads.json').read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),PIN)
        plan=json.loads(raw)
        self.assertIs(plan['activation'],False)
        self.assertIs(plan['nativeInstalled'],False)
        self.assertEqual(len(plan['rows']),8)
        java=(HERE/'CanonicalPairNative.java').read_text()
        self.assertIn(PIN,java)
        for row in plan['rows']:
            self.assertNotEqual(row['site'],'reedglass')
            a,b=row['roles']
            self.assertEqual([a['role'],b['role']],[1,2])
            x,y,z=a['feet'];xx,yy,zz=b['feet']
            self.assertEqual(y,yy);self.assertEqual(abs(x-xx)+abs(z-zz),1)
            for seat in (a,b):
                self.assertIn('new Pad('+','.join(map(str,seat['feet']))+',"'+seat['support']+'")',java)
        self.assertEqual(java.count('function origins_starter:authority/admit'),1)
        self.assertNotIn('onInitialize',java)
        self.assertNotIn('Event.register',java)
if __name__=='__main__':unittest.main()
