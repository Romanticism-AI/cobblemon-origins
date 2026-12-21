"""Actual HMAC fixture delivery out of order; no native server or callback mint."""
import tempfile,unittest
from pathlib import Path
from cadence import Scope,RenewablePopulation,Refused
from native_receipt import RenewableBattleReceiptAuthority
from test_cadence import FixtureAuthority,uid,A,B,POLICY
from test_native_receipt import fixture,fields,KEY
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.s=Scope(uid(1),uid(2))
    self.x=RenewablePopulation(Path(self.tmp.name),self.s,POLICY,RenewableBattleReceiptAuthority(KEY,delegate=FixtureAuthority()),fresh=True,review=True)
    self.x.reserve_spawn(A,uid(10),uid(11),100,6000,110,True)
    self.x.bind_spawn(A,1,uid(10),uid(11),110,110,True)
    self.x.claim_engagement(A,1,uid(10),uid(11),uid(20),uid(21),111,True)
    self.start=fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',self.s,fields(self.s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112))
    self.end=fixture('EXACT_NATIVE_TERMINAL',self.s,fields(self.s,'EXACT_NATIVE_TERMINAL',113))
    # Entirely independent slot advances authenticated durable clock before first native callback delivered.
    self.x.reserve_spawn(B,uid(40),uid(41),120,6000,130,True)
 def tearDown(self):
    self.x.close();self.tmp.cleanup()
 def begin(self,processing=None):
    return self.x.begin_battle(A,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,self.start,processing_now=processing)
 def end_(self,processing=None,proof=None):
    return self.x.record_terminal(A,1,uid(10),uid(11),113,113,'NATIVE_PVW_DEFEAT',self.end if proof is None else proof,actor=uid(20),session=uid(21),battle=uid(22),processing_now=processing)
 def test_delayed_start_and_terminal_preserve_durable_watermark(self):
    with self.assertRaises(Refused):self.begin()
    with self.assertRaises(Refused):self.begin(999)
    with self.assertRaises(Refused):self.begin(119)
    self.begin(120)
    self.x.bind_spawn(B,1,uid(40),uid(41),130,130,True)
    with self.assertRaises(Refused):self.end_(130,self.start)
    with self.assertRaises(Refused):self.end_(131)
    self.end_(130)
    self.assertEqual(self.x.snapshot(A)['state'],'TERMINAL')
    row=self.x.db.execute('SELECT terminal_tick,terminal_context FROM generations WHERE slot=?',(A,)).fetchone()
    self.assertEqual(row[0],113);self.assertIn('"now":113',row[1])
    self.assertEqual(self.x.db.execute('SELECT tick FROM clock').fetchone()[0],130)
    with self.assertRaises(Refused):self.end_(130)
 def test_delayed_survival_observation_still_bounded_by_actual_native_readback(self):
    self.begin(120)
    self.x.bind_spawn(B,1,uid(40),uid(41),130,130,True)
    f=fields(self.s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112);f.update(now=115,event_tick=113,reason='NATIVE_BATTLE_ABORT_SURVIVED')
    good=fixture('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',self.s,f)
    with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),115,'DISCONNECTED_IDLE',good,processing_now=130)
    with self.assertRaises(Refused):self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),115,'NATIVE_BATTLE_ABORT_SURVIVED',good,event_tick=114,processing_now=130)
    self.x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),115,'NATIVE_BATTLE_ABORT_SURVIVED',good,event_tick=113,processing_now=130)
    self.assertIsNone(self.x.snapshot(A)['engage'])
    self.assertEqual(self.x.snapshot(A)['state'],'BOUND')
if __name__=='__main__':unittest.main()
