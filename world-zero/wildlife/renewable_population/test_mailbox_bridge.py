import unittest
import test_reward_outbox as fixtures
from test_reward_outbox import Approval,KEY,A,uid
from reward_outbox import _RewardOutbox
from mailbox_bridge import _Bridge,MailboxAuthority,open_bridge,Refused
from canonical_drop_redemption import _Redemptions
from canonical_drop_outbox import Receipt

class MailApproval(MailboxAuthority):
    def review(self,scope,claim,policy,recipient,digest):return scope.world==uid(2) and recipient==uid(20)
class LostAck(_Redemptions):
    def insert_once(self,plan,digest):
        super().insert_once(plan,digest);raise TimeoutError('simulated lost reply after commit')
class BadReply(_Redemptions):
    def insert_once(self,plan,digest):return Receipt(plan.claim,digest,uid(999))

class BridgeCases(unittest.TestCase):
    setUpClass=classmethod(fixtures.LootCases.setUpClass.__func__)
    setUp=fixtures.LootCases.setUp
    reopen=fixtures.LootCases.reopen
    terminal=fixtures.LootCases.terminal
    def new_out(self):return _RewardOutbox(self.x,self.raw,KEY,Approval())
    def mailbox(self,cls=_Redemptions,world=2):return cls(self.base/'mb.sqlite',uid(world))
    def nonempty(self):
        # Test key candidates before any durable plan; creates only one fixture
        # terminal and one real held plan. Deterministic fixture KEY has a drop.
        self.terminal();out=self.new_out();held=out.stage(A,1)
        self.assertTrue(held.items,'fixture must have nonempty deterministic loot')
        return out,held
    def test_lost_ack_reopen_exact_once(self):
        out,held=self.nonempty();m=self.mailbox(LostAck)
        try:
            with self.assertRaises(TimeoutError):_Bridge(out,m,MailApproval()).stage(A,1)
            self.assertIsNotNone(m.lookup(held.claim))
        finally:m.close()
        self.reopen();m=self.mailbox()
        try:
            b=_Bridge(self.new_out(),m,MailApproval());a=b.stage(A,1);self.assertEqual(a.state,'MAILBOX_STAGED');self.assertEqual(b.stage(A,1),a)
            self.assertEqual(m.db.execute('SELECT count(*) FROM drop_receipts').fetchone()[0],1)
        finally:m.close()
    def test_bad_receipt_no_ack_and_default_off(self):
        out,held=self.nonempty();m=self.mailbox(BadReply)
        try:
            with self.assertRaises(PermissionError):open_bridge()
            with self.assertRaises(Refused):_Bridge(out,m,MailboxAuthority()).stage(A,1)
            with self.assertRaises(Refused):_Bridge(out,m,MailApproval()).stage(A,1)
            self.assertEqual(self.x.db.execute('SELECT state FROM renewable_mailbox_delivery').fetchone()[0],'PENDING')
            self.assertIsNone(m.lookup(held.claim))
        finally:m.close()
    def test_wrong_world(self):
        m=self.mailbox(world=3)
        try:
            with self.assertRaises(Refused):_Bridge(self.new_out(),m,MailApproval())
        finally:m.close()
