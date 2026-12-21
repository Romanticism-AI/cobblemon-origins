import hashlib,hmac,tempfile,unittest
from pathlib import Path
from uuid import UUID
from limited_solo_review_reader import read_limited_solo,read_original_solo,OLD_MAP,SOLO_OLD_PIN,SOLO_LATE_PIN,STAGES,LATER
def u(i):return str(UUID(int=i))
def sign(v,k):
    raw='\n'.join(v).encode('ascii')
    return raw+b'\n'+hmac.digest(k,raw,'sha256').hex().encode()+b'\n'
class LimitedSoloRead(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.base=Path(self.t.name).resolve();self.key=b's'*32;self.pin=hashlib.sha256(self.key).hexdigest();self.run='a'*32
    def tearDown(self):self.t.cleanup()
    def write(self,stage,change=None):
        domain='ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-'+('' if stage is None else 'LATE-STAGE-')
        i=[u(1),self.run,OLD_MAP if stage is None else LATER,SOLO_OLD_PIN if stage is None else SOLO_LATE_PIN,','.join(u(j) for j in range(2,7)),'F003:tackle:5']
        if stage is not None:i+=['|'.join((stage,STAGES[stage]['archive'],STAGES[stage]['packset']))]
        d=[domain+'DISPATCH-1',*i,'200','100','1234'];r=[domain+'REVIEW-1',*i,u(7),'1250','120','8','review-only-no-canonical-guardian-receipt']
        if change:change(d,r)
        for name,v in ((f'reedglass-solo-{self.run}.dispatch',d),(f'reedglass-solo-limited-scenario-{self.run}.review',r)):
            p=self.base/name;p.write_bytes(sign(v,self.key));p.chmod(0o600)
    def read(self,stage,now=160):return read_limited_solo(self.base,self.run,stage,self.key,self.pin,now)
    def test_separate_stages(self):
        for s in (None,'31','32'):
            self.write(s);p=self.read(s);self.assertEqual(s,p['stage']);self.assertEqual(p['clonePokemon'],u(4));self.assertEqual(p['directDamage'],8);self.assertFalse(p['canonicalProgression']);self.assertFalse(p['reward'])
            for other in (None,'31','32'):
                if other!=s:
                    with self.assertRaises(ValueError):self.read(other)
    def test_refusals(self):
        for change in (lambda d,r:r.__setitem__(-2,'0'),lambda d,r:r.__setitem__(-3,'99'),lambda d,r:r.__setitem__(-3,'200'),lambda d,r:r.__setitem__(-4,'1233'),lambda d,r:r.__setitem__(5,','.join(u(j) for j in (2,3,3,5,6))),lambda d,r:r.__setitem__(0,'ORIGINS-REEDGLASS-SOLO-LATE-STAGE-REVIEW-1')):
            self.write('31',change)
            with self.assertRaises(ValueError):self.read('31')
        self.write('31')
        with self.assertRaises(ValueError):self.read('31',119)
        with self.assertRaises(ValueError):read_limited_solo(self.base,self.run,'31',self.key,'0'*64,160)
    def test_original_separate_from_clone(self):
        for stage in (None,'31','32'):
            suffix=[] if stage is None else ['|'.join((stage,STAGES[stage]['archive'],STAGES[stage]['packset']))]
            domain='ORIGINS-REEDGLASS-SOLO-'+('' if stage is None else 'LATE-STAGE-')
            i=[u(1),self.run,OLD_MAP if stage is None else LATER,SOLO_OLD_PIN if stage is None else SOLO_LATE_PIN,*suffix]
            ids=[u(j) for j in range(2,6)]
            d=[domain+'DISPATCH-1',*i,*ids,'200','100','1234']
            r=[domain+'REVIEW-1',*i,u(6),*ids,'1250','120','8','review-only-no-reward']
            def publish():
                for ext,v in (('.dispatch',d),('.review',r)):
                    p=self.base/f'reedglass-solo-{self.run}{ext}';p.write_bytes(sign(v,self.key));p.chmod(0o600)
            publish()
            result=read_original_solo(self.base,self.run,stage,self.key,self.pin,160)
            self.assertEqual(result['originalPokemon'],u(3));self.assertFalse(result['canonicalProgression'])
            for other in (None,'31','32'):
                if other!=stage:
                    with self.assertRaises(ValueError):read_original_solo(self.base,self.run,other,self.key,self.pin,160)
            r[-4]='1233';publish()
            with self.assertRaises(ValueError):read_original_solo(self.base,self.run,stage,self.key,self.pin,160)
            self.write(stage)
            with self.assertRaises(ValueError):read_original_solo(self.base,self.run,stage,self.key,self.pin,160)
if __name__=='__main__':unittest.main()
