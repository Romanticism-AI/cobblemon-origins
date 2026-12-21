"""Synthetic save artifact fixtures only; never a native issuance test."""
import gzip,tempfile,unittest,struct,hmac
from hashlib import sha256
from pathlib import Path
from cadence import Scope,_digest
from saved_absence import *
from test_cadence import uid
F=b'a'*32;S=b'b'*32
def tag(k,n,v):return bytes([k])+struct.pack('>H',len(n))+n.encode()+v
def integer(n,v):return tag(3,n,struct.pack('>i',v))
def long(n,v):return tag(4,n,struct.pack('>q',v))
def arr(n,v):return tag(11,n,struct.pack('>i',len(v)//4)+v)
def string(n,v):return tag(8,n,struct.pack('>H',len(v))+v.encode())
def compound(n,v):return tag(10,n,v+b'\0')
def root(v):return b'\x0a\0\0'+v+b'\0'
def chunk(entities):
    pos=arr('Position',struct.pack('>ii',0,0))
    rows=tag(9,'Entities',b'\x0a'+struct.pack('>i',len(entities))+b''.join(e+b'\0' for e in entities))
    return root(integer('DataVersion',3955)+pos+rows)
def region(rows):
    p=chunk(rows);rec=struct.pack('>i',len(p)+1)+b'\x03'+p
    # Native free sector and arbitrary unused padding are legal.
    return b'\x00\x00\x03\x01'+b'\0'*(8192-4)+b'\xaa'*4096+rec+b'\xbb'*(4096-len(rec))
def ordinary(u):return arr('UUID',u.bytes)+string('id','minecraft:pig')
def pokemon(entity,pokemon,kind='Pokemon'):return arr('UUID',entity.bytes)+string('id','cobblemon:pokemon')+compound(kind,arr('UUID',pokemon.bytes))
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.root.chmod(0o700)
    (self.root/'entities').mkdir();self.file=self.root/'entities/r.0.0.mca'
    self.scope=Scope(uid(1),uid(2));self.a=SavedAbsenceAuthority(F,S)
    self.fields=dict(slot='leegrass-moss-seam/bed-01',generation=1,entity=uid(10).hex,pokemon=uid(11).hex,terminal_serial='a'*64,terminal_tick=113,reason='NATIVE_PVW_DEFEAT',saved_tick=120,boot=uid(3).hex)
    self.expected={k:v for k,v in self.fields.items() if k not in ('terminal_tick','boot')};self.expected['now']=121
    self.level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',120))))
    (self.root/'level.dat').write_bytes(self.level)
 def tearDown(self):self.tmp.cleanup()
 def make(self,rows,*,raw=None,fields=None):
    self.file.write_bytes(region(rows) if raw is None else raw)
    f=fields or self.fields;ctx=_digest(['NATIVE_SAVE_FLUSH',self.scope.fields(),f])
    serial=sha256((DOMAIN+'\x00'+ctx).encode()).hexdigest()
    body='\t'.join((DOMAIN,serial,ctx,str(f['saved_tick']))).encode()
    flush=body+b'\t'+hmac.digest(F,body,'sha256').hex().encode()+b'\n'
    m=canonical(dict(schema=MANIFEST,scope=self.scope.fields(),flush=serial,fields=f,levelSha256=sha256(self.level).hexdigest(),entityRegions={'entities/r.0.0.mca':sha256(self.file.read_bytes()).hexdigest()}))
    return SnapshotInput(self.root,flush,m,hmac.digest(S,m,'sha256'))
 def check(self,x):return self.a.review(KIND,self.scope,self.expected,x)
 def test_exact_unrelated_native_save(self):
    x=self.make([ordinary(uid(99)),pokemon(uid(98),uid(97))])
    self.assertIsNotNone(self.check(x));self.assertEqual(self.check(x),self.check(x))
 def test_both_aliases_and_tethering(self):
    for rows in ([ordinary(uid(10))],[ordinary(uid(11))],[pokemon(uid(98),uid(11))],[pokemon(uid(98),uid(10),'Tethering')]):
        self.assertIsNone(self.check(self.make(rows)))
 def test_scope_signature_roster_and_file_change(self):
    x=self.make([ordinary(uid(99))])
    self.assertIsNone(self.a.review(KIND,Scope(uid(1),uid(4)),self.expected,x))
    self.assertIsNone(self.check(SnapshotInput(x.root,x.flush,x.manifest,b'x'*32)))
    extra=self.root/'entities/r.1.0.mca';extra.write_bytes(self.file.read_bytes())
    self.assertIsNone(self.check(x));extra.unlink()
    self.file.write_bytes(region([ordinary(uid(98))]));self.assertIsNone(self.check(x))
 def test_bad_flush_and_save_clock(self):
    x=self.make([ordinary(uid(99))])
    self.assertIsNone(self.check(SnapshotInput(x.root,x.flush[:-2]+b'x\n',x.manifest,x.tag)))
    self.assertIsNone(self.check(self.make([ordinary(uid(99))],fields={**self.fields,'terminal_tick':120})))
    self.assertIsNone(self.check(self.make([ordinary(uid(99))],fields={**self.fields,'reason':'NATIVE_CAPTURE'})))
 def test_external_and_overlap(self):
    x=self.make([ordinary(uid(99))]);r=bytearray(self.file.read_bytes());r[3*4096+4]=131
    self.assertIsNone(self.check(self.make([],raw=bytes(r))))
    r=bytearray(region([ordinary(uid(99))]));r[4:8]=r[:4]
    self.assertIsNone(self.check(self.make([],raw=bytes(r))))
if __name__=='__main__':unittest.main()
