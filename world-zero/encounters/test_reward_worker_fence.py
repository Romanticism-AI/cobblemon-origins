"""Exact fixture native ingress → scheduler → stage-gated dungeon leases."""
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'/'native'))
from test_guardian_progression_handoff import KEY,WORLD,UUIDS,packet,prepared
from guardian_inbox import Inbox
# Exact same Scheduler class consumed by Inbox.apply_fixture.
from encounters.scheduler import Participant,Proof,Scheduler,catalog

RULE='fixture:capstone-mail'


class RewardWorkerFence(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/'guardian.sqlite'

    def opened(self):
        s=Scheduler(self.db,catalog(),fixture=True)
        self.addCleanup(s.close)
        return s

    @staticmethod
    def native_victory(s,dungeon,party,t,*,egg=False,rule=None):
        a,b,unearned=party
        entity,pokemon,event,_,_,_=UUIDS[3:]
        offset=len(dungeon)*100
        from uuid import UUID
        entity,pokemon,event=(str(UUID(int=UUID(q).int+offset)) for q in (entity,pokemon,event))
        run=prepared(s,dungeon,party,t,rule)
        assert s.bind_native_entity(run,entity,WORLD,t+3)
        inbox=Inbox(s.db,KEY,catalog(),fixture=True)
        assert inbox.bind(run,WORLD,entity,pokemon,t+4)
        assert inbox.ingest(*packet(run,entity,pokemon,event,t+4,(a,b)),t+4)=='fixture-staged'
        assert inbox.apply_fixture(s,run,WORLD,t+4)=='fixture-applied'
        if egg:
            assert s.record(Proof(run+'-egg',run,a,'egg','server-ritual',t+5,participants=(a,b)),WORLD,t+5)=='advanced'
        assert s.record(Proof(run+'-return-a',run,a,'return','server-spatial',t+8),WORLD,t+8)=='return-witnessed'
        assert s.record(Proof(run+'-return-b',run,b,'return','server-spatial',t+10),WORLD,t+12)=='complete'
        return run

    def capstone(self):
        party=UUIDS[:3]
        s=self.opened()
        # Only qualified previous clear owners can enter the actual
        # milestone chain. The third current member earned early proof
        # via the existing solo-compatible fixture helper.
        from encounters.test_encounters import visit_fixture
        for then,dungeon in ((10,'moraine'),(25,'iceglass')):
            visit_fixture(s,dungeon,WORLD,[Participant(p,10,'articuno') for p in party],then)
        run=self.native_victory(s,'whiteout',party,40,egg=True,rule=RULE)
        old_rows=s.db.execute('SELECT id,player FROM outbox WHERE run=? ORDER BY player',(run,)).fetchall()
        self.assertEqual([p for _,p in old_rows],list(party[:2]))
        s.close()
        return run,old_rows

    def test_signed_capstone_reward_cannot_be_leased_before_its_last_return(self):
        run,expected=self.capstone()
        s=self.opened()
        self.assertEqual(s.db.execute('SELECT observed FROM runs WHERE id=?',(run,)).fetchone(),(50,))
        self.assertIsNone(s.claim(49,60))
        self.assertEqual(s.db.execute('SELECT count(*) FROM outbox WHERE lease_until IS NOT NULL').fetchone(),(0,))
        for receipt,owner in expected:
            lease=s.claim(50,60)
            self.assertEqual(lease.payload,(receipt,run,owner,RULE))
            self.assertTrue(s.acknowledge(lease,'fixture-delivery-'+owner,now=50))
        self.assertIsNone(s.claim(60,70))

    def test_unleased_ack_cannot_erase_pending_earned_reward(self):
        run,[(row,owner),_]=self.capstone()
        s=self.opened()
        self.assertFalse(s.acknowledge(row,'fixture-spurious-ack'))
        lease=s.claim(50,60)
        self.assertEqual(lease.payload,(row,run,owner,RULE))
        self.assertTrue(s.acknowledge(lease,'fixture-intended-ack',now=50))
        s.close()
        s=self.opened()
        self.assertTrue(s.acknowledge(row,'fixture-intended-ack'))
        self.assertFalse(s.acknowledge(row,'fixture-different-ack'))

    def test_pending_orphan_unqualified_or_changed_egg_cannot_be_claimed(self):
        run,expected=self.capstone()
        s=self.opened()
        with s.db:
            s.db.execute("INSERT INTO outbox(id,run,player,policy,dispatch_order) VALUES('orphan','missing','x',?,99)",(RULE,))
            s.db.execute("INSERT INTO outbox(id,run,player,policy,dispatch_order) VALUES('unearned',?,?,?,100)",
                         (run,UUIDS[2],RULE))
            s.db.execute('DELETE FROM egg_witness WHERE run=? AND player=?',(run,UUIDS[0]))
        receipt,owner=expected[1]
        self.assertEqual(s.claim(50,60).payload,(receipt,run,owner,RULE))
        self.assertIsNone(s.claim(50,60))
        self.assertFalse(s.acknowledge('orphan','no'))
        self.assertFalse(s.acknowledge('unearned','no'))

    def test_unattested_legacy_lease_keeps_receipt_but_needs_fresh_review(self):
        run,[(receipt,owner),_]=self.capstone()
        with sqlite3.connect(self.db) as db:
            db.execute('UPDATE outbox SET lease_until=60 WHERE id=?',(receipt,))
        s=self.opened()
        self.assertFalse(s.acknowledge(receipt,'old-unattested-lease'))
        self.assertNotEqual(s.claim(55,59).receipt,receipt)
        lease=s.claim(60,70)
        self.assertEqual(lease.payload,(receipt,run,owner,RULE))
        self.assertTrue(s.acknowledge(lease,'fresh-reviewed-lease',now=60))


    def test_renewed_lease_rejects_stale_worker_across_two_restarts(self):
        from dataclasses import replace
        run,[(receipt,owner),other]=self.capstone()
        a=self.opened()
        old=a.claim(50,58)
        self.assertEqual(old.payload,(receipt,run,owner,RULE))
        # Leave the other owner behind a separate outstanding lease so
        # the first receipt is the only eligible retry at 58.
        self.assertEqual(a.claim(50,90).receipt,other[0])
        self.assertFalse(a.acknowledge(old,'past-deadline',now=58))
        self.assertFalse(a.acknowledge(old,'before-issued',now=49))
        a.close()
        b=self.opened()
        fresh=b.claim(58,70)
        self.assertEqual(fresh.payload,old.payload)
        self.assertNotEqual(fresh.token,old.token)
        b.close()
        c=self.opened()
        self.assertFalse(c.acknowledge(old,'stale-worker',now=59))
        self.assertFalse(c.acknowledge(receipt,'unattested-worker',now=59))
        self.assertFalse(c.acknowledge(replace(fresh,player=other[1]),'wrong-seat',now=59))
        self.assertFalse(c.acknowledge(replace(fresh,run='other-attempt'),'wrong-run',now=59))
        self.assertEqual(c.db.execute('SELECT delivery,lease_token FROM outbox WHERE id=?',(receipt,)).fetchone(),
                         (None,fresh.token))
        self.assertTrue(c.acknowledge(fresh,'fresh-worker',now=59))
        self.assertTrue(c.acknowledge(receipt,'fresh-worker'))
        self.assertFalse(c.acknowledge(old,'different-identity',now=60))
        self.assertIsNone(c.claim(70,90))


if __name__=='__main__':
    unittest.main()
