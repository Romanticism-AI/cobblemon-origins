"""Tampering regressions against separately provided producer payloads."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import unittest
from hashlib import sha256

from verify_current_rehearsal import payloads, members, TOP, TERRAIN
from build_private_rehearsal_save import WORLD, CFG
from private_rehearsal_policy import PACKS

def archive(entries):
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for key,value in entries.items():
            z.writestr(key,value)
    return ZipFile(stream)

class IndependentSources(unittest.TestCase):
    def setUp(self):
        self.terrain={f'region/r.{i}.0.mca':b'region'+str(i).encode() for i in range(42)}
        self.runtime={'datapacks/'+n:n.encode() for n in PACKS}
        self.runtime['Trial-Verification.json']=b'{"independent":true}'
        self.proof=b'{"terrain":true}'
        self.world={n:b'' for n in TOP}
        self.world.update({WORLD+'/'+n:b for n,b in self.terrain.items()})
        self.world.update({WORLD+'/'+n:b for n,b in self.runtime.items() if n.startswith('datapacks/')})
        self.world['Trial-Verification.json']=self.runtime['Trial-Verification.json']
        self.world['Region-Preview-Verification.json']=self.proof
        self.world['World-Region-SHA256.json']=json.dumps({'source_archive_sha256':TERRAIN,
            'regions':{n:sha256(b).hexdigest() for n,b in self.terrain.items()}}).encode()
        self.world['server.properties.example']=''.join(f'{k}={v}\n' for k,v in CFG.items()).encode()
        self.world['whitelist.json.example']=b'[]\n'

    def run_payloads(self):
        with archive(self.world) as w, archive(self.terrain) as t, archive(self.runtime) as r:
            return payloads(w,t,r,self.proof)

    def test_independent_source_roundtrip(self):
        self.assertEqual(self.run_payloads(),(42,18))

    def test_self_consistent_region_forgery_refused(self):
        n=next(iter(self.terrain))
        self.world[WORLD+'/'+n]=b'forged'
        proof=json.loads(self.world['World-Region-SHA256.json'])
        proof['regions'][n]=sha256(b'forged').hexdigest()
        self.world['World-Region-SHA256.json']=json.dumps(proof).encode()
        with self.assertRaisesRegex(ValueError,'region differs from independent source'):
            self.run_payloads()

    def test_self_consistent_pack_and_receipt_forgery_refused(self):
        n='datapacks/'+PACKS[0]
        self.world[WORLD+'/'+n]=b'forged'
        self.world['Trial-Verification.json']=json.dumps({'pack_sha256':{PACKS[0]:sha256(b'forged').hexdigest()}}).encode()
        with self.assertRaisesRegex(ValueError,'runtime pack differs from independent source'):
            self.run_payloads()

    def test_foreign_file_or_preauthorized_player_refused(self):
        self.world['eula.txt']=b'eula=true'
        with self.assertRaisesRegex(ValueError,'extra or missing'):
            self.run_payloads()
        self.world.pop('eula.txt')
        self.world['whitelist.json.example']=b'[{"name":"x"}]'
        with self.assertRaisesRegex(ValueError,'non-pristine'):
            self.run_payloads()

    def test_traversal_and_duplicates_refused(self):
        self.world['../malicious']=b'x'
        with self.assertRaisesRegex(ValueError,'unsafe archive member'):
            self.run_payloads()
        stream=BytesIO()
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            with ZipFile(stream,'w') as z:
                z.writestr('x','one')
                z.writestr('x','two')
        with ZipFile(stream) as z:
            with self.assertRaisesRegex(ValueError,'duplicate'):
                members(z,100)

if __name__=='__main__':
    unittest.main()
