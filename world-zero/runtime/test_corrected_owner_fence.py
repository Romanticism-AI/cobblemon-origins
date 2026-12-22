import unittest,tempfile,os
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
import stage33_owner_fence as old
U=lambda n:str(UUID(int=n))
H=lambda n:format(n,'064x')
class Host:
 def current_authenticated(self,p,t):return True
 def exclusive_native_freeze(self,p,t):return True
 def no_native_dispatch(self,p):return True
 def independently_durable_lane_commit(self,s):return True
class Test(unittest.TestCase):
 def test_native_wire_if_supplied(self):
  fixture=os.getenv('ORIGINS_CORRECTED_OWNER_WIRE')
  p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(1),U(2),U(3),U(4),U(5),'ORIGIN',1,1<<33,(1<<33)+30,'a'*64)
  raw=canonical(dict(plan=p.body(),phase="STARTED",tick=(1<<33)+1))
  tag=digest(bytes([4])*32,DOMAIN+b"PERMIT\0"+raw,"sha256").hex()
  if fixture:
   rows=Path(fixture).read_text().splitlines()
   self.assertEqual(rows,[raw.decode(),tag])
  else:self.assertTrue(p.valid())

 def test_exact_two_scopes_and_replay(self):
  keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};coordinator=b'Z'*32
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'corrected.sqlite';j=CorrectedOwnerFenceJournal(p,U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,coordinator,Host())
   a=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(1),U(2),U(3),U(4),U(5),'ORIGIN',1,2**33,2**33+40,H(1))
   sign=lambda b:digest(keys[b.lane],DOMAIN+b'PLAN\0'+canonical(b.body()),'sha256')
   claim=j.reserve(a,sign(a),a.observed)
   self.assertEqual(json.loads(claim.payload)['plan']['stage'],WOODLAND)
   self.assertFalse(compare_digest(claim.tag,digest(coordinator,old.DOMAIN+b'PERMIT\0'+claim.payload,'sha256')))
   b=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(1),U(2),U(3),U(4),U(6),'GEAR',1,a.observed,a.expires,H(2))
   with self.assertRaises(Refused):j.reserve(b,sign(b),b.observed)
   j.start(a,sign(a),a.observed+1)
   with self.assertRaises(Refused):j.start(a,sign(a),a.observed+1)
   s=Settlement(a,H(3),H(4),a.observed+2);tag=digest(keys[a.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
   j.settle(s,tag);j.close()
   j=CorrectedOwnerFenceJournal(p,U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,coordinator,Host())
   self.assertIsNotNone(j.release_permit(a))
   with self.assertRaises(Refused):j.reserve(a,sign(a),a.observed)
   j.close()
   with self.assertRaises(Refused):CorrectedOwnerFenceJournal(p,U(1),U(2),PITH,GEOMETRY[PITH],PACKSET,keys,coordinator,Host())
   oldkeys={k:keys[k] for k in old.LANES}
   with self.assertRaises(old.Refused):old.OwnerFenceJournal(p,U(1),U(2),oldkeys,coordinator,Host())
if __name__=='__main__':unittest.main()
