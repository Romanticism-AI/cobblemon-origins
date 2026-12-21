"""Synthetic sealed native export only; no actual stage33 world or signer."""
import tempfile,unittest,hmac,json
from pathlib import Path
from hashlib import sha256
from cadence import _digest,Refused
from fifty_scope import FiftyScope,FiftyAuthority,FiftyPopulation,POLICY,NAME
from fifty_saved_absence import FiftySavedAbsenceAuthority,DOMAIN,MANIFEST
from saved_absence import SnapshotInput,SavedAbsenceAuthority,canonical,KIND
from test_cadence import uid
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from test_fifty_scope import fixture,F,N,R
import gzip
FLUSH=b'f'*32;SNAP=b's'*32
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name)
    self.root=self.base/'snapshot';self.root.mkdir(mode=0o700);(self.root/'entities').mkdir();self.file=self.root/'entities/r.0.0.mca'
    self.s=FiftyScope(uid(1),uid(2));self.a=FiftySavedAbsenceAuthority(FLUSH,SNAP)
    self.level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',120))));(self.root/'level.dat').write_bytes(self.level)
    self.f=dict(slot='needlewind-tarns-sneasel/bed-01',generation=1,entity=uid(10).hex,pokemon=uid(11).hex,terminal_serial='a'*64,terminal_tick=113,reason='NATIVE_PVW_DEFEAT',saved_tick=120,boot=uid(3).hex)
    self.e={k:v for k,v in self.f.items() if k not in ('terminal_tick','boot')};self.e['now']=121
 def tearDown(self):self.tmp.cleanup()
 def make(self,rows,*,domain=DOMAIN,manifest=MANIFEST):
    self.file.write_bytes(region(rows));ctx=_digest(['NATIVE_SAVE_FLUSH',self.s.fields(),self.f]);serial=sha256((domain+'\x00'+ctx).encode()).hexdigest()
    body='\t'.join((domain,serial,ctx,str(self.f['saved_tick']))).encode();flush=body+b'\t'+hmac.digest(FLUSH,body,'sha256').hex().encode()+b'\n'
    m=canonical(dict(schema=manifest,scope=self.s.fields(),flush=serial,fields=self.f,levelSha256=sha256(self.level).hexdigest(),entityRegions={'entities/r.0.0.mca':sha256(self.file.read_bytes()).hexdigest()}))
    return SnapshotInput(self.root,flush,m,hmac.digest(SNAP,m,'sha256'))
 def test_scope_separate_and_alias_refusal(self):
    x=self.make([ordinary(uid(99))]);self.assertIsNotNone(self.a.review(KIND,self.s,self.e,x))
    self.assertIsNone(SavedAbsenceAuthority(FLUSH,SNAP).review(KIND,self.s,self.e,x))
    old=self.make([ordinary(uid(99))],domain='ORIGINS-RENEWABLE-SAVE-FLUSH-V1',manifest='ORIGINS-RENEWABLE-STOPPED-WORLD-EXPORT-V1')
    self.assertIsNone(self.a.review(KIND,self.s,self.e,old))
    self.assertIsNone(self.a.review(KIND,self.s,self.e,self.make([pokemon(uid(99),uid(11))])))
    self.assertIsNone(self.a.review(KIND,self.s,{**self.e,'reason':'NATIVE_CAPTURE'},self.make([ordinary(uid(99))])))
 def test_four_independent_keys_and_exact_ledger_terminal(self):
    with self.assertRaises(Refused):FiftyAuthority(F,N,R,saved_absence=FiftySavedAbsenceAuthority(N,SNAP))
    a=FiftyAuthority(F,N,R,saved_absence=self.a);db=self.base/'db';db.mkdir(mode=0o700)
    ns=dict(slots=sorted(a.slots),candidateRates=POLICY,namespace=NAME)
    x=FiftyPopulation(db,self.s,F,a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,ns))
    try:
      s=a.slots[self.f['slot']];c=dict(slot=s.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,now=100,day=6000,planned=110,species=s.species,realm=s.realm,level=s.level,region=s.region,witness=s.witness)
      def gate(k,e):return dict(schema='ORIGINS-FIFTY-REGIONAL-ADMISSION-V1',scope=self.s.fields(),purpose=k,slot=s.slot,generation=1,actor=uid(20).hex,session=uid(21).hex,realm=s.realm,characterLevel=s.level,regionalMilestoneLevel=6,observed=99,expires=130,nativeRegionalProofSha='a'*64)
      k='SAFE_NATIVE_SPAWN_PREPARE';x.reserve_spawn(s.slot,uid(10),uid(11),100,6000,110,fixture(k,self.s,c,gate(k,c)))
      c={k:v for k,v in c.items() if k not in ('day','planned')};c.update(now=110,family=s.family,event_tick=110)
      k='EXACT_NATIVE_ADD_AND_LOAD';ob=fixture(k,self.s,c);boundSerial=a.review(k,self.s,c,ob).serial;x.bind_spawn(s.slot,1,uid(10),uid(11),110,110,ob)
      self.assertIsNone(x.retired_original_witness(s.slot,1,uid(10),uid(11),boundSerial))
      c.pop('event_tick');c.update(now=111,actor=uid(20).hex,session=uid(21).hex)
      k='FIRST_NATIVE_ENGAGEMENT';x.claim_engagement(s.slot,1,uid(10),uid(11),uid(20),uid(21),111,fixture(k,self.s,c,gate(k,c)))
      c.update(now=112,event_tick=112,battle=uid(22).hex)
      k='ACTUAL_NATIVE_BATTLE_ACCEPTED';x.begin_battle(s.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,fixture(k,self.s,c))
      k='EXACT_NATIVE_TERMINAL';c.update(now=113,event_tick=113,reason='NATIVE_PVW_DEFEAT');x.record_terminal(s.slot,1,uid(10),uid(11),113,113,c['reason'],fixture(k,self.s,c),actor=uid(20),session=uid(21),battle=uid(22))
      serial=x.db.execute('SELECT terminal_serial FROM generations WHERE slot=?',(s.slot,)).fetchone()[0]
      self.f['terminal_serial']=serial
      from fifty_renewal_batch import pending,readiness,apply,BatchItem
      self.assertEqual(readiness(x)['status'],'WAIT_REAL_NATIVE_FLUSH_AND_SEALED_STOPPED_EXPORT')
      self.assertEqual(len(pending(x)),1);terminal=pending(x)[0]
      with self.assertRaises(Refused):x.confirm_saved_absence(s.slot,1,uid(10),uid(11),999,120,self.make([ordinary(uid(99))]))
      with self.assertRaises(Refused):apply(x,(BatchItem(terminal,120,self.make([pokemon(uid(99),uid(11))])),))
      due=apply(x,(BatchItem(terminal,120,self.make([ordinary(uid(99))])),))[0][2]
      self.assertGreater(due,120);self.assertEqual(x.snapshot(s.slot)['state'],'COOLDOWN')
      self.assertEqual(readiness(x)['status'],'NO_ELIGIBLE_TERMINAL')
      self.assertEqual(x.retired_original_witness(s.slot,1,uid(10),uid(11),boundSerial)['savedTick'],120)
      self.assertIsNone(x.retired_original_witness(s.slot,1,uid(99),uid(11),boundSerial))
      with self.assertRaises(Refused):apply(x,(BatchItem(terminal,120,self.make([ordinary(uid(99))])),))
    finally:x.close()
if __name__=='__main__':unittest.main()
