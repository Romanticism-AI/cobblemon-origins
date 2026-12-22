"""Same exact V2 physical ledger, independently durable ordinary and capture P/B."""
import hmac,json,unittest
import test_capture_generation_scope as f
from test_cadence import uid
from capture_generation_scope import CAPTURE,ORDINARY,Refused,Conflict,REGION
from mode_capture_spawn_ack import signed_ack as capture_ack
from mode_ordinary_spawn_ack import signed_ack as ordinary_ack
KEY=b'd'*32
class Cases(unittest.TestCase):
    setUp=f.Test.setUp;tearDown=f.Test.tearDown;prepare=f.Test.prepare;gates=f.Test.gates;reserve=f.Test.reserve
    def ack(self,slot,phase,observed,expires):
        return ordinary_ack(self.x,slot.slot,1,phase,observed,expires,KEY)
    def bind(self,slot,e,p):
        fields=self.x._context(self.x._slot(self.x.db,slot.slot),110,event_tick=110)
        self.x.bind_spawn(slot.slot,1,uid(e),uid(p),110,110,f.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,fields))
    def test_both_modes_keep_exact_signed_p_b_on_same_world(self):
        self.reserve(self.slot,ORDINARY,10,11,20,21)
        self.reserve(self.other,CAPTURE,30,31,40,41,42)
        a=self.ack(self.slot,'PENDING',100,110)
        c=capture_ack(self.x,self.other.slot,1,'PENDING',100,110,KEY)
        self.assertNotEqual(a.payload,c.payload)
        self.assertEqual(a.tag,hmac.digest(KEY,a.payload,'sha256'))
        self.assertNotIn('reservation',json.loads(a.payload)[1])
        with self.assertRaises(Refused):self.ack(self.other,'PENDING',100,110)
        with self.assertRaises(Refused):capture_ack(self.x,self.slot.slot,1,'PENDING',100,110,KEY)
        self.bind(self.slot,10,11);self.bind(self.other,30,31)
        a=self.ack(self.slot,'BOUND',110,120)
        c=capture_ack(self.x,self.other.slot,1,'BOUND',110,120,KEY)
        self.assertNotEqual(a.payload,c.payload)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'BOUND')
        self.assertEqual(self.x.snapshot(self.other.slot)['state'],'BOUND')
        self.assertEqual(self.x.db.execute('SELECT count(*) FROM capture_preparations').fetchone()[0],2)
        self.assertEqual(self.x.db.execute('SELECT count(*) FROM capture_bound').fetchone()[0],2)
        self.assertEqual(self.x.db.execute('SELECT count(*) FROM aliases').fetchone()[0],4)
        with self.assertRaises(Refused):self.x.capture_mode_witness(self.slot.slot,1)
        self.assertEqual(self.x.capture_mode_witness(self.other.slot,1)['actor'],uid(40).hex)
        with self.assertRaises(Refused):self.x.claim_engagement(self.other.slot,1,uid(30),uid(31),uid(40),uid(41),111,True)
        # Actual same capture owner cannot simultaneously reserve ordinary PvW.
        row=self.x._slot(self.x.db,self.slot.slot)
        def claim(actor,session):
            e=self.x._context(row,111,actor=uid(actor).hex,session=uid(session).hex)
            g=dict(schema=REGION,scope=self.s.fields(),purpose='FIRST_NATIVE_ENGAGEMENT',slot=self.slot.slot,generation=1,
                actor=uid(actor).hex,session=uid(session).hex,realm=self.slot.realm,characterLevel=self.slot.level,
                regionalMilestoneLevel=6,observed=110,expires=130,nativeRegionalProofSha='a'*64)
            self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(actor),uid(session),111,
                f.fixture('FIRST_NATIVE_ENGAGEMENT',self.s,e,g))
        with self.assertRaises(Conflict):claim(40,41)
        claim(20,21)
        self.assertEqual(self.x.db.execute('SELECT engage FROM slots WHERE slot=?',(self.slot.slot,)).fetchone()[0],'RESERVED')
    def test_same_slot_global_alias_and_old_unretained_fail(self):
        self.reserve(self.slot,ORDINARY)
        with self.assertRaises(Refused):self.reserve(self.slot,CAPTURE,50,51,52,53,54)
        with self.assertRaises(Conflict):self.reserve(self.other,CAPTURE,11,51,52,53,54)
        self.x.db.execute('DELETE FROM capture_preparations WHERE slot=?',(self.slot.slot,))
        with self.assertRaises(Refused):self.ack(self.slot,'PENDING',100,110)
    def test_tamper_ordinary_ball_or_b_proof(self):
        self.reserve(self.slot,ORDINARY);self.bind(self.slot,10,11)
        self.x.db.execute("UPDATE capture_preparations SET ball_payload=?",(b'fake',))
        with self.assertRaises(Refused):self.ack(self.slot,'BOUND',110,120)
        self.x.db.execute("UPDATE capture_preparations SET ball_payload=?",(b'',))
        self.x.db.execute("DELETE FROM proofs WHERE kind='EXACT_NATIVE_ADD_AND_LOAD'")
        with self.assertRaises(Refused):self.ack(self.slot,'BOUND',110,120)
if __name__=='__main__':unittest.main()
