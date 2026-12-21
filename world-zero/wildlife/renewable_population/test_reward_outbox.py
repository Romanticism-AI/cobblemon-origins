"""Detached actual durable terminal/loot stage conservation, no inventory grants."""
import os,tempfile,unittest,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from cadence import RenewablePopulation,Scope,Refused,Conflict
from test_cadence import FixtureAuthority,POLICY,A,B,uid
from reward_outbox import LootAuthority,_RewardOutbox,source_book,public_open,_digest

KEY=bytes(range(1,33))
class Approval(LootAuthority):
    def review(self,scope,policy,rows):
        return scope.archive=='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9' and len(policy)==64 and len(rows)==90
class LootCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not path:raise unittest.SkipTest('exact Stage II registry not provided')
        cls.raw=Path(path).read_bytes()
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.base=Path(self.t.name);self.scope=Scope(uid(1),uid(2))
        self.auth=FixtureAuthority();self.x=RenewablePopulation(self.base,self.scope,POLICY,self.auth,fresh=True,review=True);self.addCleanup(lambda:self.x.close())
    def reopen(self):
        self.x.close();self.x=RenewablePopulation(self.base,self.scope,POLICY,self.auth,review=True)
    def terminal(self,slot=A,g=1,e=10,p=11,a=20,s=21,b=22,now=100):
        gen=self.x.reserve_spawn(slot,uid(e),uid(p),now,6000,now+10,True);self.assertEqual(gen,g)
        self.x.bind_spawn(slot,g,uid(e),uid(p),now+10,now+10,True)
        self.x.claim_engagement(slot,g,uid(e),uid(p),uid(a),uid(s),now+11,True)
        self.x.begin_battle(slot,g,uid(e),uid(p),uid(a),uid(s),uid(b),now+12,now+12,True)
        self.x.record_terminal(slot,g,uid(e),uid(p),now+13,now+13,'NATIVE_PVW_DEFEAT',True,actor=uid(a),session=uid(s),battle=uid(b))
    def test_exact_complete_candidate_rates(self):
        policy,tables,rows=source_book(self.raw)
        self.assertEqual(len(tables),90);self.assertEqual(sum(r['numericBasis']=='supplementary_13_proposal' for r in rows),13)
        self.assertEqual(len(policy),64)
        self.assertTrue(all(len(p.drops)==2 for p in tables.values()))
        with self.assertRaises(PermissionError):public_open()
        with self.assertRaises(Refused):_RewardOutbox(self.x,self.raw,KEY,LootAuthority())
    def test_retired_generation_replay_and_next_generation(self):
        out=_RewardOutbox(self.x,self.raw,KEY,Approval())
        with self.assertRaises(Refused):out.stage(A,1)
        self.terminal();due=self.x.confirm_saved_absence(A,1,uid(10),uid(11),114,114,True)
        # Deliberately stage only after old slot cleared, then reopen.
        p=out.stage(A,1);self.assertEqual(p.recipient,uid(20).hex)
        self.assertEqual(p.state,'HELD_CANDIDATE')
        self.reopen();again=_RewardOutbox(self.x,self.raw,KEY,Approval());self.assertEqual(again.stage(A,1),p)
        with self.assertRaises(Refused):_RewardOutbox(self.x,self.raw,b'x'*32,Approval())
        self.terminal(g=2,e=50,p=51,a=60,s=61,b=62,now=due)
        p2=again.stage(A,2);self.assertNotEqual(p.claim,p2.claim);self.assertEqual(again.stage(A,1),p)
        self.assertEqual(self.x.db.execute('SELECT count(*) FROM renewable_loot_outbox').fetchone()[0],2)
    def test_capture_and_edited_terminal_refused(self):
        out=_RewardOutbox(self.x,self.raw,KEY,Approval())
        self.terminal();self.x.db.execute("UPDATE generations SET terminal_context='{}' WHERE slot=?",(A,))
        with self.assertRaises(Refused):out.stage(A,1)
        g=self.x.reserve_spawn(B,uid(50),uid(51),120,6000,130,True)
        self.x.bind_spawn(B,g,uid(50),uid(51),130,130,True)
        self.x.claim_engagement(B,g,uid(50),uid(51),uid(60),uid(61),131,True)
        self.x.record_terminal(B,g,uid(50),uid(51),132,132,'NATIVE_CAPTURE',True,actor=uid(60),session=uid(61))
        with self.assertRaises(Refused):out.stage(B,g)
    def test_independent_connection_same_claim(self):
        self.terminal();bar=threading.Barrier(2)
        def a(_):
            x=RenewablePopulation(self.base,self.scope,POLICY,self.auth,review=True)
            try:
                out=_RewardOutbox(x,self.raw,KEY,Approval());bar.wait();return out.stage(A,1)
            finally:x.close()
        with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(a,(1,2)))
        self.assertEqual(rows[0],rows[1]);self.assertEqual(self.x.db.execute('SELECT count(*) FROM renewable_loot_outbox').fetchone()[0],1)
if __name__=='__main__':unittest.main()
