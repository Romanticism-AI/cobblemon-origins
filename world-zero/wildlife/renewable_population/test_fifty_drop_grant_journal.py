import os,unittest,hmac
from pathlib import Path
import test_fifty_rewards as fixtures
from test_fifty_rewards import AcceptLoot,AcceptMailbox,uid
from reward_outbox import _RewardOutbox
from mailbox_bridge import _Bridge
from canonical_drop_redemption import _Redemptions
from fifty_drop_grant_journal import _Journal,SignedSaveAuthority,GrantAuthority,Placement,wire_prefix,open_live
from cadence import Refused
KEY=bytes(range(1,33))
class Authority(SignedSaveAuthority):
    def prepare(self,scope,attempt):return scope.world==uid(2) and attempt.owner==uid(20).hex and attempt.session==uid(77).hex
class Tests(unittest.TestCase):
    setUp=fixtures.Cases.setUp
    tearDown=fixtures.Cases.tearDown
    gate=fixtures.Cases.gate
    reserve=fixtures.Cases.reserve
    terminal=fixtures.Cases.terminal
    def test_native_cross_language_grant_wire(self):
        from fifty_drop_grant_journal import Attempt
        from fifty_scope import FiftyScope
        from hashlib import sha256
        scope=FiftyScope(uid(4),uid(2));a=Attempt(scope.fields(),'c58bc2a284c0ff59d985a9fe569efc9deecce0662241624d580c07af90ac7fd5','d048de9bce2d724d767e255b1668e404421defd0532612a6eee396e36c8e2725','00bdd7428fa96637da76f5cccc03d4d59b651d6525abca7db6ed9b7e731540d3',uid(1).hex,uid(3).hex,'frostpine-hollow/bed-01',1,'a'*64,'1a12f4df7184addc9c548afe416db82bfe2f0c15fce3fee26dc2ac8dc3e515bf',(Placement('origins:drop_shared_glacial_shard',4,63,64),),'1b839a50e922c05e5da8122f57900026995b0355310220cc54bd9693d82fbbbe','1e00ad5e5cc6d18e9b9771f3d57644b576e7c4bb2ecb77f0957fd76e68d55bb5',0,0)
        self.assertEqual(sha256(wire_prefix(a).encode()).hexdigest(), '45dadc97e601c9251263fad7090db2f3c53b2f0af47669170194b99176245bd6')
    def test_exact_once_grant_after_lost_ack_and_scope_fence(self):
        cat=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not cat:self.skipTest('exact catalog required')
        self.terminal();out=_RewardOutbox(self.x,Path(cat).read_bytes(),KEY,AcceptLoot());held=out.stage(self.slot.slot,1);self.assertTrue(held.items);placements=tuple(Placement(x[0],i,0,1) for i,x in enumerate(sorted(held.items)))
        mb=_Redemptions(self.path/'mb.sqlite',uid(2));self.addCleanup(mb.close);b=_Bridge(out,mb,AcceptMailbox());j=_Journal(b,Authority(KEY));args=(self.slot.slot,1,uid(20),uid(77),placements,'a'*64,'b'*64,0,0)
        with self.assertRaises(PermissionError):open_live()
        with self.assertRaises(Refused):_Journal(b,GrantAuthority()).start(*args)
        a,state=j.start(*args);self.assertEqual(state,'STARTED');self.assertEqual(j.start(*args),(a,'STARTED'))
        with self.assertRaises(Refused):j.start(self.slot.slot,1,uid(20),uid(77),placements,'a'*64,'c'*64,0,0)
        with self.assertRaises(Refused):j.acknowledge(a,('fake','0'*64))
        body=wire_prefix(a)+'|'+'d'*64;tag=hmac.digest(KEY,body.encode(),'sha256').hex();receipt=j.acknowledge(a,(body,tag));self.assertEqual(receipt.save_commit_digest,'d'*64);self.assertEqual(j.acknowledge(a,(body,tag)),receipt)
        self.assertEqual(j.start(*args),(a,'COMMITTED'));self.assertIsNone(mb.prepare(held.claim,uid(20)))
        with self.assertRaises(Refused):j.start(self.slot.slot,1,uid(20),uid(78),placements,'a'*64,'b'*64,0,0)
        self.assertEqual(mb.db.execute('SELECT count(*) FROM fifty_grant_attempt').fetchone()[0],1)
if __name__=='__main__':unittest.main()
