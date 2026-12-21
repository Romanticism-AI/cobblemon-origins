"""Synthetic protocol HMAC fixture; no native token or production signer."""
import hmac,tempfile,unittest
from hashlib import sha256
from pathlib import Path
from cadence import Scope,RenewablePopulation,Refused,_digest,candidate_policy
from native_receipt import DOMAIN,RenewableBattleReceiptAuthority
from test_cadence import FixtureAuthority,uid,POLICY,A
KEY=bytes(range(32))
def fixture(kind,scope,fields,key=KEY):
    ctx=_digest([kind,scope.fields(),fields])
    serial=sha256((DOMAIN+'\x00'+kind+'\x00'+ctx).encode()).hexdigest()
    body='\t'.join((DOMAIN,kind,serial,ctx,str(fields['now']))).encode()
    return body+b'\t'+hmac.digest(key,body,'sha256').hex().encode()+b'\n'
def fields(scope,kind,tick):
    p=candidate_policy(POLICY)[A]
    d=dict(slot=A,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,now=tick,
       family=p.family,species=p.species,realm=p.realm,level=p.level,region=p.region,witness=p.witness,
       actor=uid(20).hex,session=uid(21).hex,battle=uid(22).hex,event_tick=tick)
    if kind=='EXACT_NATIVE_TERMINAL':d['reason']='NATIVE_PVW_DEFEAT'
    return d
class Test(unittest.TestCase):
 def test_native_golden_and_wrong_scope(self):
    s=Scope(uid(1),uid(2));a=RenewableBattleReceiptAuthority(KEY)
    start=fields(s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112);end=fields(s,'EXACT_NATIVE_TERMINAL',113)
    p=fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',s,start);q=fixture('EXACT_NATIVE_TERMINAL',s,end)
    self.assertEqual(a.review('ACTUAL_NATIVE_BATTLE_ACCEPTED',s,start,p).context,'79576390a34d02bdbce13c9791499439aa9951997a15804e6ff73dacaabaaae0')
    self.assertEqual(a.review('EXACT_NATIVE_TERMINAL',s,end,q).context,'35a923418c3c5686e073d743afa3cd6bfc5e3c7523010aac549642bac2259038')
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',s,end,p))
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',Scope(uid(1),uid(3)),end,q))
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',s,{**end,'now':114},q))
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',s,{**end,'actor':uid(99).hex},q))
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',s,{**end,'reason':'NATIVE_CAPTURE'},q))
    self.assertIsNone(a.review('EXACT_NATIVE_TERMINAL',s,end,fixture('EXACT_NATIVE_TERMINAL',s,end,b'x'*32)))
    self.assertIsNone(a.review('SAFE_NATIVE_SPAWN_PREPARE',s,end,q))
 def test_actual_survival_fixture_uses_later_tick_and_cannot_retire(self):
    s=Scope(uid(1),uid(2));a=RenewableBattleReceiptAuthority(KEY,delegate=FixtureAuthority())
    f=fields(s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112);f.update(now=115,event_tick=113,reason='NATIVE_BATTLE_ABORT_SURVIVED')
    raw=fixture('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',s,f)
    self.assertEqual(a.review('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',s,f,raw).context,'ff8ed232fb91a60b9c9d16050e10b08a466da2e637713f22ecb11f25a101455a')
    self.assertIsNone(a.review('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',s,{**f,'now':113},raw))
    self.assertIsNone(a.review('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',s,{**f,'now':154},raw))
    with tempfile.TemporaryDirectory() as d:
        x=RenewablePopulation(Path(d),s,POLICY,a,fresh=True,review=True)
        try:
            x.reserve_spawn(A,uid(10),uid(11),100,6000,110,True);x.bind_spawn(A,1,uid(10),uid(11),110,110,True)
            x.claim_engagement(A,1,uid(10),uid(11),uid(20),uid(21),111,True)
            p=fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',s,fields(s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112))
            x.begin_battle(A,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,p)
            with self.assertRaises(Refused):x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),115,'NATIVE_BATTLE_ABORT_SURVIVED',raw,event_tick=114)
            x.release_engagement(A,1,uid(10),uid(11),uid(20),uid(21),115,'NATIVE_BATTLE_ABORT_SURVIVED',raw,event_tick=113)
            self.assertEqual(x.snapshot(A)['state'],'BOUND');self.assertIsNone(x.snapshot(A)['engage'])
            with self.assertRaises(Refused):x.reserve_spawn(A,uid(50),uid(51),1000,6000,1010,True)
        finally:x.close()
 def test_exact_start_and_terminal_receipt_through_real_ledger(self):
    s=Scope(uid(1),uid(2));a=RenewableBattleReceiptAuthority(KEY,delegate=FixtureAuthority())
    with tempfile.TemporaryDirectory() as d:
        x=RenewablePopulation(Path(d),s,POLICY,a,fresh=True,review=True)
        try:
            x.reserve_spawn(A,uid(10),uid(11),100,6000,110,True);x.bind_spawn(A,1,uid(10),uid(11),110,110,True)
            x.claim_engagement(A,1,uid(10),uid(11),uid(20),uid(21),111,True)
            with self.assertRaises(Refused):x.begin_battle(A,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,True)
            p=fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',s,fields(s,'ACTUAL_NATIVE_BATTLE_ACCEPTED',112))
            x.begin_battle(A,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,p)
            q=fixture('EXACT_NATIVE_TERMINAL',s,fields(s,'EXACT_NATIVE_TERMINAL',113))
            with self.assertRaises(Refused):x.record_terminal(A,1,uid(10),uid(11),113,113,'NATIVE_PVW_DEFEAT',p,actor=uid(20),session=uid(21),battle=uid(22))
            x.record_terminal(A,1,uid(10),uid(11),113,113,'NATIVE_PVW_DEFEAT',q,actor=uid(20),session=uid(21),battle=uid(22))
            self.assertEqual(x.snapshot(A)['state'],'TERMINAL')
            with self.assertRaises(Refused):x.confirm_saved_absence(A,1,uid(10),uid(11),114,114,False)
        finally:x.close()
if __name__=='__main__':unittest.main()
