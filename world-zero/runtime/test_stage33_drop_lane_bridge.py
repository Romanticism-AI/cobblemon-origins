import os,unittest,hmac
from pathlib import Path
from stage33_drop_lane_bridge import DropBridge
from stage33_owner_fence import OwnerFenceJournal,Plan,LANES,Refused,DOMAIN,canonical
from test_fifty_rewards import Cases,AcceptLoot,AcceptMailbox,uid
from test_fifty_drop_grant_journal import Authority,KEY
from reward_outbox import _RewardOutbox
from mailbox_bridge import _Bridge
from canonical_drop_redemption import _Redemptions
from fifty_drop_grant_journal import _Journal,Placement,wire_prefix
from cadence import Refused as DropRefused
KEYS={k:bytes([i+55])*32 for i,k in enumerate(sorted(LANES))}
class H:
    bridge=None;durable=False
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def no_native_dispatch(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.durable and self.bridge.durable_matches(s)
class Test(unittest.TestCase):
    setUp=Cases.setUp;tearDown=Cases.tearDown;gate=Cases.gate;reserve=Cases.reserve;terminal=Cases.terminal
    def test_drop_exact_native_ack_shared_freeze_lost_response(self):
        cat=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not cat:self.skipTest('exact catalog required')
        self.terminal();out=_RewardOutbox(self.x,Path(cat).read_bytes(),KEY,AcceptLoot());held=out.stage(self.slot.slot,1)
        placements=tuple(Placement(x[0],i,0,1) for i,x in enumerate(sorted(held.items)))
        mb=_Redemptions(self.path/'drop-shared-mail.sqlite',uid(2));self.addCleanup(mb.close)
        local=_Journal(_Bridge(out,mb,AcceptMailbox()),Authority(KEY));h=H()
        shared=OwnerFenceJournal(self.path/'owner-shared.sqlite',str(self.s.world),str(self.s.deployment),KEYS,b'z'*32,h);self.addCleanup(shared.close)
        bridge=DropBridge(shared,local,KEYS['DROP']);h.bridge=bridge
        a=local.propose(self.slot.slot,1,uid(20),uid(77),placements,'a'*64,'b'*64,0,0)
        p=Plan(shared.world,shared.deployment,str(uid(20)),str(uid(77)),str(uid(95)),'DROP',1,120,160,bridge.intent(a))
        wire=wire_prefix(a)+'|'+'d'*64;tag=hmac.digest(KEY,wire.encode(),'sha256').hex()
        with self.assertRaises(Refused):bridge.accept(p,a,wire,tag,121)
        bridge.prepare(p,a,120);bridge.dispatch(p,a,121)
        rival=Plan(shared.world,shared.deployment,p.owner,p.session,str(uid(96)),'GEAR_CRAFT',1,121,151,'c'*64)
        with self.assertRaises(Refused):shared.reserve(rival,hmac.digest(KEYS['GEAR_CRAFT'],DOMAIN+b'PLAN\0'+canonical(rival.body()),'sha256'),121)
        with self.assertRaises(Refused):bridge.accept(p,a,wire,'f'*64,122)
        with self.assertRaises(Refused):bridge.accept(p,a,wire,tag,122)
        self.assertEqual(shared.outstanding(p.owner)[1],'started')
        self.assertEqual(mb.db.execute("SELECT state FROM fifty_grant_attempt WHERE claim=?",(a.claim,)).fetchone(),('COMMITTED',))
        h.durable=True
        self.assertEqual(bridge.accept(p,a,wire,tag,125)[0],'settled')
        self.assertEqual(bridge.accept(p,a,wire,tag,130)[0],'replay')
        self.assertIsNone(shared.outstanding(p.owner))
        self.assertIsNone(mb.prepare(a.claim,uid(20)))
        mb.db.execute("UPDATE fifty_drop_shared_proof SET tag=? WHERE claim=?",('e'*64,a.claim))
        with self.assertRaises(Refused):bridge.accept(p,a,wire,tag,132)
if __name__=='__main__':unittest.main()
