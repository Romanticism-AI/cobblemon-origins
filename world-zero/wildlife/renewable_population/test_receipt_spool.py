"""Synthetic exact HMAC transport fixtures, no native callback."""
import tempfile,unittest
from pathlib import Path
from cadence import Scope,RenewablePopulation,Refused
from native_receipt import RenewableBattleReceiptAuthority
from receipt_spool import ingest,canonical
from test_cadence import FixtureAuthority,uid,A,B,POLICY
from test_native_receipt import fixture,fields,KEY
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.spool=self.base/'spool';self.spool.mkdir(mode=0o700);db=self.base/'db';db.mkdir(mode=0o700)
    self.s=Scope(uid(1),uid(2));self.x=RenewablePopulation(db,self.s,POLICY,RenewableBattleReceiptAuthority(KEY,delegate=FixtureAuthority()),fresh=True,review=True)
    self.x.reserve_spawn(A,uid(10),uid(11),100,6000,110,True);self.x.bind_spawn(A,1,uid(10),uid(11),110,110,True)
    self.x.claim_engagement(A,1,uid(10),uid(11),uid(20),uid(21),111,True)
    self.x.reserve_spawn(B,uid(40),uid(41),120,6000,130,True)
 def tearDown(self):self.x.close();self.tmp.cleanup()
 def put(self,k,tick,**changes):
    f=fields(self.s,k,tick);seal=fixture(k,self.s,f);serial=seal.decode().split('\t')[2]
    p=self.spool/(serial+'.receipt');p.write_bytes(canonical(dict(kind=k,scope=self.s.fields(),fields={**f,**changes},seal=seal.hex())));p.chmod(0o600)
    return serial
 def test_exact_out_of_order_transport_and_repeat(self):
    start=self.put('ACTUAL_NATIVE_BATTLE_ACCEPTED',112);end=self.put('EXACT_NATIVE_TERMINAL',113)
    with self.assertRaises(Refused):ingest(self.x,self.spool,end)
    self.assertEqual(ingest(self.x,self.spool,start),'DURABLY_INGESTED')
    self.assertEqual(ingest(self.x,self.spool,end),'DURABLY_INGESTED')
    self.assertEqual(ingest(self.x,self.spool,start),'ALREADY_DURABLE')
    self.assertEqual(ingest(self.x,self.spool,end),'ALREADY_DURABLE')
    self.assertEqual(self.x.snapshot(A)['state'],'TERMINAL')
 def test_modified_fields_invalid_and_file_mode(self):
    serial=self.put('ACTUAL_NATIVE_BATTLE_ACCEPTED',112,actor=uid(99).hex)
    with self.assertRaises(Refused):ingest(self.x,self.spool,serial)
    serial=self.put('ACTUAL_NATIVE_BATTLE_ACCEPTED',112)
    (self.spool/(serial+'.receipt')).chmod(0o644)
    with self.assertRaises(Refused):ingest(self.x,self.spool,serial)
    self.assertEqual(self.x.snapshot(A)['engage'],'RESERVED')
if __name__=='__main__':unittest.main()
