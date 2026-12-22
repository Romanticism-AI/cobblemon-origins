from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID
from hmac import digest
from stage33_owner_fence import *

def u(n):return str(UUID(int=n))
KEYS={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))}
COORD=b'z'*32
class Host:
    current=True;frozen=True;unstarted=True;durable=True
    def current_authenticated(self,*a):return self.current
    def exclusive_native_freeze(self,*a):return self.frozen
    def no_native_dispatch(self,*a):return self.unstarted
    def independently_durable_lane_commit(self,*a):return self.durable
    def independent_joint_native_commit(self,*a):return self.durable
class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.path=Path(self.tmp.name)/'owners.db';self.host=Host();self.j=self.open()
    def tearDown(self):self.j.close();self.tmp.cleanup()
    def open(self):return OwnerFenceJournal(self.path,u(1),u(2),KEYS,COORD,self.host)
    def p(self,nonce=5,lane='GEAR',revision=1,owner=3,session=4,now=2**33):
        return Plan(u(1),u(2),u(owner),u(session),u(nonce),lane,revision,now,now+80,'a'*64)
    def tag(self,p):return digest(KEYS[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
    def receipt(self,p,now=None,sha='b'):
        s=Settlement(p,sha*64,'c'*64,p.observed+1 if now is None else now)
        return s,digest(KEYS[p.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
    def test_cross_lane_restart_and_timeout(self):
        p=self.p();self.j.reserve(p,self.tag(p),p.observed);permit=self.j.start(p,self.tag(p),p.observed)
        self.assertEqual(permit.tag,digest(COORD,DOMAIN+b'PERMIT\0'+permit.payload,'sha256'))
        same=self.p(6,'WORKSHOP')
        with self.assertRaises(Refused):self.j.reserve(same,self.tag(same),same.observed)
        self.j.quarantine(p);self.assertFalse(self.j.expire(p,p.expires+100))
        self.j.close();self.j=self.open();self.assertEqual(self.j.outstanding(p.owner),(p,'quarantined',p.observed))
        self.host.durable=False
        with self.assertRaises(Refused):self.j.settle(*self.receipt(p,p.expires+500))
        self.host.durable=True;self.assertEqual(self.j.settle(*self.receipt(p,p.expires+500)),'settled')
        self.assertEqual(self.j.settle(*self.receipt(p,p.expires+500)),'replay');self.assertIsNone(self.j.outstanding(p.owner))
        q=self.p(7,'WORKSHOP',2,now=p.expires+501);self.j.reserve(q,self.tag(q),q.observed)
    def test_reserved_expiry_and_parallel_users(self):
        p=self.p();self.j.reserve(p,self.tag(p),p.observed)
        q=self.p(8,'HARVEST',owner=9,session=10);self.j.reserve(q,self.tag(q),q.observed)
        self.host.unstarted=False
        with self.assertRaises(Refused):self.j.expire(p,p.expires+1)
        self.host.unstarted=True;self.assertTrue(self.j.expire(p,p.expires+1));self.assertIsNone(self.j.outstanding(p.owner));self.assertEqual(self.j.outstanding(q.owner)[0],q)
        next=self.p(6,'TALENT',now=p.expires+2);self.j.reserve(next,self.tag(next),next.observed)
    def test_wrong_key_and_no_native_freeze(self):
        p=self.p();self.host.current=False
        with self.assertRaises(Refused):self.j.reserve(p,self.tag(p),p.observed)
        self.host.current=True
        with self.assertRaises(Refused):self.j.reserve(p,b'x'*32,p.observed)
        self.j.reserve(p,self.tag(p),p.observed);self.host.frozen=False
        with self.assertRaises(Refused):self.j.start(p,self.tag(p),p.observed)
        self.host.frozen=True;self.j.start(p,self.tag(p),p.observed)
        with self.assertRaises(Refused):self.j.start(p,self.tag(p),p.observed)
        s,t=self.receipt(p)
        with self.assertRaises(Refused):self.j.settle(s,b'x'*32)
        self.assertEqual(self.j.settle(s,t),'settled')
        with self.assertRaises(Refused):self.j.settle(*self.receipt(p,sha='d'))
    def test_paired_title_fence(self):
        a=self.p(5,"TITLE_TRANSFER");b=self.p(8,"TITLE_TRANSFER",owner=9,session=10)
        with self.assertRaises(Refused):self.j.reserve(a,self.tag(a),a.observed)
        p,q=self.j.reserve_pair(a,self.tag(a),b,self.tag(b),a.observed)
        self.assertIsNone(self.j.release_permit(a))
        with self.assertRaises(Refused):self.j.start(a,self.tag(a),a.observed)
        self.j.start_pair(a,self.tag(a),b,self.tag(b),a.observed)
        ar,at=self.receipt(a)
        br=Settlement(b,"d"*64,"e"*64,b.observed+1)
        bt=digest(KEYS[b.lane],DOMAIN+b"SETTLE\0"+canonical(br.body()),"sha256")
        with self.assertRaises(Refused):self.j.settle(ar,at)
        self.host.durable=False
        with self.assertRaises(Refused):self.j.settle_pair(ar,at,br,bt)
        self.assertIsNone(self.j.release_permit(a));self.host.durable=True
        self.assertEqual(self.j.settle_pair(ar,at,br,bt),"settled")
        self.assertIsNotNone(self.j.release_permit(a));self.assertIsNotNone(self.j.release_permit(b))
        self.assertEqual(self.j.settle_pair(ar,at,br,bt),"replay")
    def test_capture_barter_expiry_is_paired(self):
        a=self.p(5,"CAPTURE_BARTER");b=self.p(8,"CAPTURE_BARTER",owner=9,session=10)
        self.j.reserve_pair(a,self.tag(a),b,self.tag(b),a.observed)
        with self.assertRaises(Refused):self.j.expire(a,a.expires+1)
        self.host.unstarted=False
        with self.assertRaises(Refused):self.j.expire_pair(a,b,a.expires+1)
        self.assertIsNotNone(self.j.outstanding(a.owner));self.assertIsNotNone(self.j.outstanding(b.owner))
        self.host.unstarted=True;self.assertTrue(self.j.expire_pair(a,b,a.expires+1))
        self.assertIsNone(self.j.outstanding(a.owner));self.assertIsNone(self.j.outstanding(b.owner))
    def test_closed(self):
        with self.assertRaises(PermissionError):open_native_owner_fence(self.path)
if __name__=='__main__':unittest.main()
