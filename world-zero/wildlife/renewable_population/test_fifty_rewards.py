"""Exact stage33 fixture proof: same genuine-shaped terminal, separate XP and loot approvals.
No native callback, no client, no live payment."""
import os,unittest
from pathlib import Path
from dataclasses import replace
import test_fifty_scope as fixtures
from test_fifty_scope import fixture,uid
from fifty_scope import ARCHIVE,STAGE
from cadence import Refused,Conflict
from fifty_hunt_xp import _XP,ProfileAuthority,Profile,open_live
from hunt_progression import XP,MILESTONES
from reward_outbox import _RewardOutbox,LootAuthority
from mailbox_bridge import _Bridge,MailboxAuthority
from canonical_drop_redemption import _Redemptions
class AcceptProfile(ProfileAuthority):
    def review(self,scope,p,session,terminal,slot,generation):return scope.stage==STAGE and p.owner==uid(20) and session==uid(21) and generation==1
    def acknowledge(self,scope,claim,expected,opaque):return 'b'*64 if opaque==expected else None
class AcceptLoot(LootAuthority):
    def review(self,scope,policy,rows):return getattr(scope,'stage',None)==STAGE and len(rows)==90
class AcceptMailbox(MailboxAuthority):
    def review(self,scope,claim,policy,recipient,digest):return getattr(scope,'stage',None)==STAGE and recipient==uid(20)
class Cases(unittest.TestCase):
    setUp=fixtures.Test.setUp
    tearDown=fixtures.Test.tearDown
    gate=fixtures.Test.gate
    reserve=fixtures.Test.reserve
    def terminal(self):
        k='SAFE_NATIVE_SPAWN_PREPARE';self.reserve(self.gate(k,self.e))
        ctx={k:self.e[k] for k in ('slot','generation','entity','pokemon','species','realm','level','region','witness')};ctx.update(now=110,family=self.slot.family,event_tick=110)
        self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,ctx))
        k='FIRST_NATIVE_ENGAGEMENT';ctx.pop('event_tick');ctx.update(now=111,actor=uid(20).hex,session=uid(21).hex)
        self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,fixture(k,self.s,ctx,self.gate(k,ctx)))
        k='ACTUAL_NATIVE_BATTLE_ACCEPTED';ctx.update(now=112,battle=uid(22).hex,event_tick=112)
        self.x.begin_battle(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),112,112,fixture(k,self.s,ctx))
        k='EXACT_NATIVE_TERMINAL';ctx.update(now=113,event_tick=113,reason='NATIVE_PVW_DEFEAT')
        self.x.record_terminal(self.slot.slot,1,uid(10),uid(11),113,113,'NATIVE_PVW_DEFEAT',fixture(k,self.s,ctx),actor=uid(20),session=uid(21),battle=uid(22))
    def profile(self):
        lv=max(7,self.slot.level);return Profile(uid(20),uid(2),self.slot.realm,1,XP[lv-1],lv,lv-1,0,True,True,MILESTONES[self.slot.realm][:2])
    def test_cross_language_native_commit_wire(self):
        from fifty_hunt_xp import projection_wire,HeldXP,SignedCommitAuthority
        from fifty_scope import FiftyScope
        from hunt_progression import Projection
        import hmac,hashlib
        scope=FiftyScope(uid(9),uid(2));p=Profile(uid(1),uid(2),'Articuno',2,3,3,2,0,True,True,())
        held=HeldXP('2'*64,'6'*64,'frostpine-hollow/bed-01',1,uid(1).hex,uid(3).hex,p,Projection('EARNED',4,3,2,1,False));expected=projection_wire(scope,held)
        wire=expected+'|'+'f'*64;key=bytes(range(1,33));tag=hmac.digest(key,wire.encode(),'sha256').hex()
        self.assertEqual(hashlib.sha256(wire.encode()).hexdigest(),'89c8537c22b650de9be87692b859640f709a87e370dd3518d823b1b7dc1ada91')
        self.assertEqual(tag,'e479cb2468ded94e65cc45b1005e4a2dd283476f42fceb91aed2e4b92a361017')
        verifier=SignedCommitAuthority(key);self.assertEqual(verifier.acknowledge(scope,held.claim,expected,(wire,tag)),'f'*64)
        self.assertIsNone(verifier.acknowledge(scope,held.claim,expected,(wire,'0'*64)))
        self.assertIsNone(verifier.acknowledge(scope,held.claim,expected,(wire.replace(STAGE,'a'*64),tag)))
    def test_exact_two_separate_rewards(self):
        self.terminal();p=self.profile();x=_XP(self.x,AcceptProfile())
        with self.assertRaises(PermissionError):open_live()
        with self.assertRaises(Refused):_XP(self.x,ProfileAuthority()).stage(self.slot.slot,1,p,uid(21))
        with self.assertRaises(Refused):x.stage(self.slot.slot,1,p,uid(999))
        held=x.stage(self.slot.slot,1,p,uid(21));self.assertEqual(held.projection.xp,p.xp+int(abs(p.level-self.slot.level)<=1));self.assertEqual(x.stage(self.slot.slot,1,p,uid(21)),held)
        with self.assertRaises(Refused):x.stage(self.slot.slot,1,replace(p,revision=1),uid(21))
        with self.assertRaises(Refused):x.acknowledge(held,'unverified')
        # Test fake independent authority receives supplied opaque marker only; this cannot be production.
        class Durable(AcceptProfile):
            def acknowledge(self,scope,claim,expected,opaque):return 'b'*64 if opaque is True else None
        y=_XP(self.x,Durable());self.assertEqual(y.acknowledge(held,True),'ACKNOWLEDGED');self.assertEqual(y.acknowledge(held,True),'ACKNOWLEDGED')
        self.assertEqual(y.stage(self.slot.slot,1,p,uid(21)).state,'ACKNOWLEDGED')
        path=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not path:self.skipTest('exact Stage II catalog required')
        out=_RewardOutbox(self.x,Path(path).read_bytes(),bytes(range(1,33)),AcceptLoot());loot=out.stage(self.slot.slot,1)
        self.assertNotEqual(loot.claim,held.claim);self.assertEqual(loot.terminal_serial,held.terminal)
        mb=_Redemptions(self.path/'canonical-stage33-mailbox.sqlite',uid(2))
        try:
            bridge=_Bridge(out,mb,AcceptMailbox());receipt=bridge.stage(self.slot.slot,1)
            self.assertEqual(receipt.state,'MAILBOX_STAGED' if loot.items else 'EMPTY');self.assertEqual(bridge.stage(self.slot.slot,1),receipt)
            mb.db.execute('UPDATE renewable_mailbox_namespace SET scope=?',( 'old-stage',))
            with self.assertRaises(Refused):bridge.stage(self.slot.slot,1)
            with self.assertRaises(Refused):_Bridge(out,mb,AcceptMailbox())
        finally:mb.close()
if __name__=='__main__':unittest.main()
