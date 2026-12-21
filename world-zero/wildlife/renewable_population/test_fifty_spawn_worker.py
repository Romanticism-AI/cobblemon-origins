"""Synthetic signed immutable P/B worker fixture; no native mount."""
import tempfile,unittest,hmac
from pathlib import Path
from cadence import Refused
from fifty_scope import *
from fifty_spawn_worker import FiftySpawnWorker,ack_body,P,B,CLAIM,START,TERM,IDLE
from test_cadence import uid
from test_fifty_scope import fixture,F,N,R
A=b'a'*32
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.db=self.base/'db';self.db.mkdir(mode=0o700);self.spool=self.base/'spool';self.spool.mkdir(mode=0o700)
    self.s=FiftyScope(uid(1),uid(2));self.a=FiftyAuthority(F,N,R);ns=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
    self.x=FiftyPopulation(self.db,self.s,F,self.a,fresh=True,review=fixture('FRESH_NAMESPACE',self.s,ns));self.w=FiftySpawnWorker(self.x,self.spool,A)
    self.slot=next(s for s in self.a.slots.values() if s.family=='F022');self.other=next(s for s in self.a.slots.values() if s.family=='F056')
 def tearDown(self):self.x.close();self.tmp.cleanup()
 def prep(self,s,gen=1,entity=10,pokemon=11,now=100,planned=110):
    return dict(slot=s.slot,generation=gen,entity=uid(entity).hex,pokemon=uid(pokemon).hex,now=now,day=6000,planned=planned,species=s.species,realm=s.realm,level=s.level,region=s.region,witness=s.witness)
 def gate(self,e,s):
    return dict(schema=MILESTONE,scope=self.s.fields(),purpose=P,slot=e['slot'],generation=e['generation'],actor=uid(20).hex,session=uid(21).hex,realm=s.realm,characterLevel=s.level,regionalMilestoneLevel=6,observed=e['now'],expires=e['now']+40,nativeRegionalProofSha='a'*64)
 def write(self,k,e,g=None):
    o=fixture(k,self.s,e,g);r=self.a.review(k,self.s,e,o)
    p=self.spool/(r.serial+'.receipt');p.write_bytes(canonical(dict(kind=k,scope=self.s.fields(),fields=e,nativeTag=o.native_tag.hex(),regionalPayload=o.regional_gate.hex() if o.regional_gate else None,regionalTag=o.regional_tag.hex() if o.regional_tag else None)));p.chmod(0o600)
    return r.serial,r.context
 def test_delayed_signed_prepare_and_bound_ack(self):
    # Independent slot advances durable clock before first P received.
    other=self.prep(self.other,entity=40,pokemon=41,now=105,planned=115)
    s,c=self.write(P,other,self.gate(other,self.other));self.assertEqual(self.w.apply(s),'DURABLY_COMMITTED')
    e=self.prep(self.slot);serial,ctx=self.write(P,e,self.gate(e,self.slot))
    self.assertEqual(self.w.apply(serial),'DURABLY_COMMITTED');self.assertEqual(self.w.apply(serial),'ALREADY_DURABLE')
    body=ack_body(P,serial,ctx,self.s.fields(),e);self.assertEqual((self.spool/(serial+'.ack')).read_bytes(),body+b'\t'+hmac.digest(A,body,'sha256').hex().encode()+b'\n')
    # Other exact slot now advances clock beyond our real B callback.
    b={k:v for k,v in other.items() if k not in ('day','planned')};b.update(now=115,event_tick=115,family=self.other.family)
    bserial,_=self.write(B,b);self.assertEqual(self.w.apply(bserial),'DURABLY_COMMITTED')
    b={k:v for k,v in e.items() if k not in ('day','planned')};b.update(now=110,event_tick=110,family=self.slot.family)
    serial2,_=self.write(B,b);self.assertEqual(self.w.apply(serial2),'DURABLY_COMMITTED');self.assertEqual(self.w.apply(serial2),'ALREADY_DURABLE')
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'BOUND')
    with self.assertRaises(Refused):self.w.apply(serial) # stale P never re-acknowledged
 def bound(self,s,entity,pokemon,now,planned):
    e=self.prep(s,entity=entity,pokemon=pokemon,now=now,planned=planned)
    serial,_=self.write(P,e,self.gate(e,s));self.w.apply(serial)
    b={k:v for k,v in e.items() if k not in ('day','planned')};b.update(now=planned,event_tick=planned,family=s.family)
    serial,_=self.write(B,b);opaque=fixture(B,self.s,b)
    self.assertIsNone(self.x.bound_original_witness(b,opaque,serial));self.w.apply(serial)
    self.assertEqual(self.x.bound_original_witness(b,opaque,serial)['boundSerial'],serial)
    self.assertIsNone(self.x.bound_original_witness(b,opaque,'a'*64))
    b.pop('event_tick');return b
 def test_full_delayed_claim_start_terminal_and_historical_ack(self):
    e=self.bound(self.slot,10,11,100,110)
    other=self.bound(self.other,40,41,111,121)
    e.update(now=111,actor=uid(20).hex,session=uid(21).hex)
    g=self.gate(e,self.slot);g['purpose']=CLAIM
    claim,_=self.write(CLAIM,e,g);self.assertEqual(self.w.apply(claim),'DURABLY_COMMITTED')
    e.update(now=112,event_tick=112,battle=uid(22).hex)
    start,_=self.write(START,e)
    e.update(now=113,event_tick=113,reason='NATIVE_PVW_DEFEAT')
    terminal,_=self.write(TERM,e)
    with self.assertRaises(Refused):self.w.apply(terminal)
    self.assertEqual(self.w.apply(start),'DURABLY_COMMITTED')
    self.assertEqual(self.w.apply(terminal),'DURABLY_COMMITTED')
    self.assertEqual(self.w.apply(start),'ALREADY_DURABLE');self.assertEqual(self.w.apply(terminal),'ALREADY_DURABLE')
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL')
 def test_expired_idle_actual_receipt_after_other_clock_advances(self):
    e=self.bound(self.slot,10,11,100,110);e.update(now=111,actor=uid(20).hex,session=uid(21).hex)
    g=self.gate(e,self.slot);g['purpose']=CLAIM;claim,_=self.write(CLAIM,e,g);self.w.apply(claim)
    other=self.bound(self.other,40,41,175,185)
    e.update(now=171,reason='EXPIRED_IDLE',battle=None);idle,_=self.write(IDLE,e)
    self.assertEqual(self.w.apply(idle),'DURABLY_COMMITTED')
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'BOUND');self.assertIsNone(self.x.snapshot(self.slot.slot)['engage'])
    self.assertEqual(self.w.apply(idle),'ALREADY_DURABLE')
 def test_prepare_after_selected_tick_denied(self):
    other=self.prep(self.other,entity=40,pokemon=41,now=120,planned=130);s,_=self.write(P,other,self.gate(other,self.other));self.w.apply(s)
    e=self.prep(self.slot);ser,_=self.write(P,e,self.gate(e,self.slot))
    with self.assertRaises(Refused):self.w.apply(ser)
    self.assertFalse((self.spool/(ser+'.ack')).exists())
    self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'EMPTY')
if __name__=='__main__':unittest.main()
