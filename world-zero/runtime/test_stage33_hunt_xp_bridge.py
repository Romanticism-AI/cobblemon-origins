import unittest,hmac
from stage33_hunt_xp_bridge import HuntXpBridge
from stage33_owner_fence import OwnerFenceJournal,Plan,LANES,Refused,DOMAIN,canonical
from test_fifty_rewards import Cases,uid
from fifty_hunt_xp import _XP,SignedCommitAuthority,projection_wire
KEYS={k:bytes([i+55])*32 for i,k in enumerate(sorted(LANES))}
NATIVE=b'x'*32
class Native(SignedCommitAuthority):
    def review(self,scope,profile,session,terminal,slot,generation):
        return profile.owner==uid(20) and session==uid(21) and generation==1
class H:
    bridge=None;durable=False
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def no_native_dispatch(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.durable and self.bridge.durable_matches(s)
class Test(unittest.TestCase):
    setUp=Cases.setUp;tearDown=Cases.tearDown;gate=Cases.gate;reserve=Cases.reserve;terminal=Cases.terminal;profile=Cases.profile
    def test_actual_profile_signed_save_shared_owner_and_replay(self):
        self.terminal();local=_XP(self.x,Native(NATIVE));held=local.stage(self.slot.slot,1,self.profile(),uid(21));h=H()
        shared=OwnerFenceJournal(self.path/'xp-owner-shared.sqlite',str(self.s.world),str(self.s.deployment),KEYS,b'z'*32,h);self.addCleanup(shared.close)
        bridge=HuntXpBridge(shared,local,KEYS['XP']);h.bridge=bridge
        p=Plan(shared.world,shared.deployment,str(uid(20)),str(uid(21)),str(uid(95)),'XP',1,120,160,bridge.intent(held))
        wire=projection_wire(self.s,held)+'|'+'d'*64;tag=hmac.digest(NATIVE,wire.encode(),'sha256').hex()
        with self.assertRaises(Refused):bridge.accept(p,held,wire,tag,121)
        bridge.prepare(p,held,120);bridge.dispatch(p,held,121)
        rival=Plan(shared.world,shared.deployment,p.owner,p.session,str(uid(96)),'TALENT',1,121,151,'c'*64)
        with self.assertRaises(Refused):shared.reserve(rival,hmac.digest(KEYS['TALENT'],DOMAIN+b'PLAN\0'+canonical(rival.body()),'sha256'),121)
        with self.assertRaises(Refused):bridge.accept(p,held,wire,'f'*64,122)
        with self.assertRaises(Refused):bridge.accept(p,held,wire,tag,122)
        self.assertEqual(shared.outstanding(p.owner)[1],'started')
        self.assertEqual(self.x.db.execute('SELECT state FROM fifty_xp_projection WHERE claim=?',(held.claim,)).fetchone()[0],'ACKNOWLEDGED')
        h.durable=True;self.assertEqual(bridge.accept(p,held,wire,tag,125)[0],'settled')
        self.assertEqual(bridge.accept(p,held,wire,tag,130)[0],'replay')
        self.assertIsNone(shared.outstanding(p.owner))
        self.x.db.execute('UPDATE fifty_xp_shared_proof SET tag=? WHERE claim=?',('e'*64,held.claim))
        with self.assertRaises(Refused):bridge.accept(p,held,wire,tag,132)
if __name__=='__main__':unittest.main()
