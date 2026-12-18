from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from leegrass_common import REGION,WORLD,N,S,A,B,HOLLOW,RIDGE,new_footprint,line,export,read


class LeegrassAudit(TestCase):
    def test_lower_and_upper_separate_on_irregular_meadow(self):
        body=new_footprint()
        lo,hi=[line(p) for p in (HOLLOW,RIDGE)]
        self.assertEqual((lo[0],lo[-1],hi[0],hi[-1]),(A,B,A,B))
        self.assertFalse({p[::2] for p in lo[5:-5]}&{p[::2] for p in hi[5:-5]})
        x=[p[0] for p in body];z=[p[1] for p in body]
        self.assertLess(len(body)/((max(x)-min(x)+1)*(max(z)-min(z)+1)),.82)

    def test_wrong_archive_creates_no_output(self):
        with TemporaryDirectory() as d:
            d=Path(d)
            with ZipFile(d/'other.zip','x') as z:z.writestr(WORLD+'/'+REGION,b'unauthorized')
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                export(d/'other.zip',d/'not-read',d/'no-created')
            self.assertFalse((d/'no-created').exists())

    def test_exact_old_routes_and_new_owned_columns(self):
        before=os.environ.get('ORIGINS_LEEGRASS_PARENT')
        after=os.environ.get('ORIGINS_LEEGRASS_CANDIDATE')
        if not (before and after):self.skipTest('exact original and proposed native region archives required')
        with ZipFile(before) as f:old=f.read(WORLD+'/'+REGION)
        with ZipFile(after) as f:
            changed=f.read(REGION)
            proof=json.loads(f.read('Leegrass-Common-Proof.json'))
        self.assertEqual(sha256(changed).hexdigest(),proof['candidateRegion'])
        _,a=read(old);_,b=read(changed)
        self.assertTrue(all(b.get(k)==v for k,v in a.items()))
        self.assertEqual(len(b)-len(a),34728)
        self.assertEqual(len({p[::2] for p in b}-{p[::2] for p in a}),6650)
        self.assertEqual(proof['oldContacts'],[list(N),list(S)])
        self.assertEqual(proof['oldGateReachFromHome'],[148,203])
        self.assertFalse(proof['replacesRushwater'])
        self.assertFalse(proof['hasSpawnResourceOrWorldPayout'])
