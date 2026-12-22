"""Synthetic exact immutable source files and both-mode durable worker ACKs."""
import hmac,json,unittest
from pathlib import Path
from hashlib import sha256
import test_capture_generation_scope as f
import test_capture_generation_outcomes as outcomes
from capture_generation_scope import *
from mode_v2_worker import *
from test_cadence import uid

class Cases(unittest.TestCase):
    tearDown=outcomes.Cases.tearDown;prepare=f.Test.prepare;gates=f.Test.gates
    def setUp(self):
        outcomes.Cases.setUp(self);self.spool=self.path/'spool';self.spool.mkdir(mode=0o700)
        self.w=ModeV2Worker(self.x,self.spool,b'a'*32,b'd'*32)
    def put(self,k,e,g=None,b=None,key=None):
        if k in OUTCOMES:
            tag=hmac.digest(key,canonical([OUTCOME,k,self.s.fields(),e]),'sha256')
            opaque=OutcomeEnvelope(tag);r=self.x.outcomes.review(k,self.s,e,opaque);reg=rt=ball=bt=None
        else:
            opaque=f.fixture(k,self.s,e,g,b);tag=opaque.native_tag;reg,rt,ball,bt=opaque.regional,opaque.regional_tag,opaque.ball,opaque.ball_tag
            r=self.a.review(k,self.s,e,opaque)
        self.assertIsNotNone(r)
        hx=lambda x:x.hex() if x is not None else None
        p=self.spool/(r.serial+'.receipt')
        doc=dict(kind=k,scope=self.s.fields(),fields=e,nativeTag=hx(tag),regionalPayload=hx(reg),regionalTag=hx(rt),ballPayload=hx(ball),ballTag=hx(bt))
        if k in (CAPTURED,FAILED):doc['captureEvidence']={} # exact actual full stock/native evidence required; fixture deliberately absent
        p.write_bytes(canonical(doc))
        p.chmod(0o600);return r
    def read_ack(self,r,e,k):
        raw=(self.spool/(r.serial+'.ack')).read_bytes();reply=json.loads(raw)
        self.assertEqual(raw,canonical(reply))
        p=ack_payload(k,r.serial,r.context,self.s.fields(),e)
        self.assertEqual(reply['ackPayload'],p.hex())
        self.assertEqual(reply['ackTag'],hmac.digest(b'a'*32,p,'sha256').hex())
        if k in PREP|{B}:
            cu=bytes.fromhex(reply['custodyPayload'])
            self.assertEqual(reply['custodyTag'],hmac.digest(b'd'*32,cu,'sha256').hex())
            fields=json.loads(cu)[1];self.assertEqual(fields['slot'],e['slot'])
            self.assertEqual(fields['generation'],e['generation'])
            self.assertEqual(fields['entity'],e['entity']);self.assertEqual(fields['pokemon'],e['pokemon'])
        else:self.assertIsNone(reply['custodyPayload'])
    def ctx(self,slot,t,**kw):return self.x._context(self.x._slot(self.x.db,slot.slot),t,**kw)
    def prep_apply(self,s,mode,entity,pokemon,actor,session,ball=22,planned=110):
        e=self.prepare(s,mode,entity,pokemon,actor,session,ball);e['planned']=planned
        k=P if mode==ORDINARY else CP;g,b=self.gates(e,s,k,actor,session);r=self.put(k,e,g,b)
        self.assertEqual(self.w.apply(r.serial),'DURABLY_COMMITTED');self.read_ack(r,e,k)
        return r,e
    def bind(self,s,t):
        e=self.ctx(s,t,event_tick=t);r=self.put(B,e);self.assertEqual(self.w.apply(r.serial),'DURABLY_COMMITTED');self.read_ack(r,e,B);return r,e
    def test_both_modes_p_b_and_ordinary_then_capture_outcomes(self):
        r,pe=self.prep_apply(self.slot,ORDINARY,10,11,20,21,planned=124)
        c,ce=self.prep_apply(self.other,CAPTURE,30,31,40,41,42)
        self.assertGreater((self.spool/(c.serial+'.receipt')).stat().st_size,4096)
        self.assertEqual(self.w.apply(c.serial),'ALREADY_DURABLE')
        self.bind(self.other,110);b,be=self.bind(self.slot,124)
        self.assertEqual(self.w.apply(b.serial),'ALREADY_DURABLE')
        with self.assertRaises(Refused):self.w.apply(r.serial) # old P not renamed or re-ack
        e=self.ctx(self.slot,125,actor=uid(20).hex,session=uid(21).hex)
        gate=dict(schema=REGION,scope=self.s.fields(),purpose=CLAIM,slot=self.slot.slot,generation=1,actor=uid(20).hex,session=uid(21).hex,
            realm=self.slot.realm,characterLevel=self.slot.level,regionalMilestoneLevel=6,observed=125,expires=135,nativeRegionalProofSha='a'*64)
        a=self.put(CLAIM,e,gate);self.assertEqual(self.w.apply(a.serial),'DURABLY_COMMITTED');self.read_ack(a,e,CLAIM)
        e=self.ctx(self.slot,126,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,event_tick=126)
        st=self.put(START,e)
        end=self.ctx(self.slot,128,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,event_tick=128,reason='NATIVE_PVW_DEFEAT')
        term=self.put(TERM,end,key=outcomes.KEYS[0])
        with self.assertRaises(Refused):self.w.apply(term.serial)
        self.assertEqual(self.w.apply(st.serial),'DURABLY_COMMITTED');self.assertEqual(self.w.apply(term.serial),'DURABLY_COMMITTED');self.read_ack(term,end,TERM)
        cap=self.ctx(self.other,129,event_tick=129,reason='NATIVE_CAPTURE',actor=uid(40).hex,session=uid(41).hex,paidBallProofSha='b'*64,captureCallbackProofSha='d'*64)
        endc=self.put(CAPTURED,cap,key=outcomes.KEYS[1])
        with self.assertRaises(Refused):self.w.apply(endc.serial)
        self.assertFalse((self.spool/(endc.serial+'.ack')).exists())
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'TERMINAL');self.assertEqual(self.x.snapshot(self.other.slot)['state'],'BOUND')
    def test_failed_capture_and_wrong_scope_or_mode(self):
        self.prep_apply(self.slot,CAPTURE,10,11,20,21,22)
        self.bind(self.slot,110)
        cap=self.ctx(self.slot,115,event_tick=115,reason='NATIVE_CAPTURE_FAILED',actor=uid(20).hex,session=uid(21).hex,
            paidBallProofSha='b'*64,actualFailureProofSha='d'*64,releasedOriginalIdleProof='e'*64)
        r=self.put(FAILED,cap,key=outcomes.KEYS[1]);p=self.spool/(r.serial+'.receipt')
        original=p.read_bytes();m=json.loads(original);m['scope']['world']=uid(99).hex;p.write_bytes(canonical(m));p.chmod(0o600)
        with self.assertRaises(Refused):self.w.apply(r.serial)
        p.write_bytes(original)
        with self.assertRaises(Refused):self.w.apply(r.serial)
        self.assertFalse((self.spool/(r.serial+'.ack')).exists())
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'BOUND')
        self.assertIsNone(self.x.db.execute('SELECT terminal_battle FROM generations').fetchone()[0])
    def test_past_native_prepare_never_reacked_and_independent_keys(self):
        p,_=self.prep_apply(self.slot,ORDINARY,10,11,20,21)
        q,_=self.prep_apply(self.other,ORDINARY,30,31,40,41,planned=124)
        self.bind(self.other,124)
        with self.assertRaises(Refused):self.w.apply(p.serial)
        with self.assertRaises(Refused):ModeV2Worker(self.x,self.spool,f.N,b'd'*32)
        with self.assertRaises(Refused):ModeV2Worker(self.x,self.spool,b'a'*32,b'a'*32)
        # a different fixed ACK is never overwritten, even after lost transport
        (self.spool/(q.serial+'.ack')).write_bytes(b'bad')
        with self.assertRaises(Refused):self.w.apply(q.serial)
if __name__=='__main__':unittest.main()
