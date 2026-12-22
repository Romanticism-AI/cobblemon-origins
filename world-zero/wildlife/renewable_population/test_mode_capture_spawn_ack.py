"""Synthetic durable P/B rows and exact native wire; no game or stock write."""
import hmac,json,unittest
from hashlib import sha256
import test_capture_generation_scope as f
from capture_generation_scope import CAPTURE,ORDINARY,Refused
from mode_capture_spawn_ack import signed_ack
from test_cadence import uid
KEY=b'd'*32
class Cases(unittest.TestCase):
    setUp=f.Test.setUp;tearDown=f.Test.tearDown;prepare=f.Test.prepare;gates=f.Test.gates;reserve=f.Test.reserve
    def bind(self):
        fields=self.x._context(self.x._slot(self.x.db,self.slot.slot),110,event_tick=110)
        self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,f.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,fields))
    def ack(self,phase,observed,expires,key=KEY):
        return signed_ack(self.x,self.slot.slot,1,phase,observed,expires,key)
    def test_no_ack_without_signed_durable_rows(self):
        with self.assertRaises(Refused):self.ack('PENDING',100,110)
        self.reserve(self.slot,ORDINARY)
        with self.assertRaises(Refused):self.ack('PENDING',100,110)
    def test_p_and_b_wire(self):
        self.reserve(self.slot,CAPTURE)
        with self.assertRaises(Refused):self.ack('BOUND',110,120)
        a=self.ack('PENDING',100,110);m=json.loads(a.payload)[1]
        self.assertEqual(a.tag,hmac.digest(KEY,a.payload,'sha256'))
        self.assertEqual(m['preparedSerial'],self.x.db.execute('SELECT serial FROM capture_preparations').fetchone()[0])
        self.assertIsNone(m['boundSerial'])
        self.assertEqual(m['reservation'],uid(22).hex)
        for args in (('PENDING',111,112),('PENDING',100,121),('PENDING',100,110,f.N)):
            with self.assertRaises(Refused):self.ack(*args)
        self.bind();b=self.ack('BOUND',110,120);n=json.loads(b.payload)[1]
        self.assertEqual(n['preparedSerial'],m['preparedSerial']);self.assertNotEqual(n['boundSerial'],n['preparedSerial'])
        self.assertEqual(b.tag,hmac.digest(KEY,b.payload,'sha256'))
        self.assertEqual(n['boundSerial'],self.x.db.execute('SELECT insert_serial FROM generations').fetchone()[0])
        with self.assertRaises(Refused):self.ack('PENDING',110,120)
        with self.assertRaises(Refused):self.ack('BOUND',109,120)
        # No mutation/re-signing fabricated from an absent proof row.
        self.x.db.execute('DELETE FROM proofs WHERE serial=?',(n['boundSerial'],))
        with self.assertRaises(Refused):self.ack('BOUND',110,120)
    def test_refuse_tampered_p_b(self):
        self.reserve(self.slot,CAPTURE)
        self.x.db.execute("UPDATE capture_preparations SET native_tag=?",(b'x'*32,))
        with self.assertRaises(Refused):self.ack('PENDING',100,110)
if __name__=='__main__':unittest.main()
