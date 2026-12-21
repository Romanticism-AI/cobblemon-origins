import hashlib,hmac,tempfile,unittest,os
from pathlib import Path
from uuid import UUID
from late_guardian_stage_review_reader import verify_readonly_pair,STAGES,LATER,ARENA
from symmetric_guardian_spool import HEADER
def u(i):return str(UUID(int=i))
def envelope(data,key):
    data=data.encode();return HEADER+b'\n'+str(len(data)).encode()+b'\n'+hmac.digest(key,data,'sha256').hex().encode()+b'\n'+data
class Reader(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.base=Path(self.t.name).resolve();self.key=b'k'*32
        self.pin=hashlib.sha256(self.key).hexdigest();self.run='a'*32
    def tearDown(self):self.t.cleanup()
    def write(self,stage,claim_stage=None,receipt_stage=None,bare=False,changed=False):
        def wrap(kind,actual,inner):
            if bare:return inner
            p=STAGES[actual];return '\n'.join((f'ORIGINS-GUARDIAN-MULTI-LATE-STAGE-{kind}-1',actual,p['archive'],p['packset'],inner))
        d='\n'.join(('ORIGINS-GUARDIAN-MULTI-DISPATCH-1',self.run,'moraine',LATER,ARENA,*[u(i) for i in range(1,9)],'200','100','55'))
        r='\n'.join(('ORIGINS-GUARDIAN-MULTI-FULL-MAP-REVIEW-1',self.run,'minecraft:overworld','moraine',u(10),u(1),u(2),u(5),u(6),u(7),u(8),
                     '120','3','5','attack','both',LATER,ARENA))
        if changed:r=r.replace(u(8),u(9))
        for suffix,data in (('.dispatch',wrap('DISPATCH',claim_stage or stage,d)),('.review',wrap('REVIEW',receipt_stage or stage,r))):
            path=self.base/f'guardian-multi-{self.run}{suffix}'
            path.write_bytes(envelope(data,self.key));path.chmod(0o600)
    def test_exact_stage_readonly(self):
        for s in ('31','32'):
            self.write(s);p=verify_readonly_pair(self.base,self.run,s,self.key,self.pin,160)
            self.assertEqual(s,p['stage']);self.assertTrue(p['readOnly']);self.assertFalse(p['canonicalProgression']);self.assertFalse(p['reward'])
            with self.assertRaises(ValueError):verify_readonly_pair(self.base,self.run,'32' if s=='31' else '31',self.key,self.pin,160)
    def test_refusals(self):
        for kw in (dict(claim_stage='31',receipt_stage='32'),dict(bare=True),dict(changed=True)):
            self.write('31',**kw)
            with self.assertRaises(ValueError):verify_readonly_pair(self.base,self.run,'31',self.key,self.pin,160)
        self.write('31')
        with self.assertRaises(ValueError):verify_readonly_pair(self.base,self.run,'31',self.key,'0'*64,160)
        with self.assertRaises(ValueError):verify_readonly_pair(self.base,self.run,'31',self.key,self.pin,119)
if __name__=='__main__':unittest.main()
