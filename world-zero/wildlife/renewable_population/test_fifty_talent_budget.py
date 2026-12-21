import unittest
import test_fifty_rewards as fixtures
from test_fifty_rewards import AcceptProfile,uid
from fifty_hunt_xp import _XP,Profile
from fifty_talent_budget import _Budget,TalentAuthority,TalentState,REQUIRES,NODES,open_live
from cadence import Refused
from hunt_progression import XP
class TalentApproval(TalentAuthority):
    def review(self,scope,kind,payload):return kind in ('FRESH_ALTERNATE_NO_LEGACY_WRITER','ABSOLUTE_ACKNOWLEDGED_XP_NO_ADDITIONAL_AWARD','PROPOSED_ONLY_CHOICE_NO_LEGACY_WRITER')
class Tests(unittest.TestCase):
    setUp=fixtures.Cases.setUp
    tearDown=fixtures.Cases.tearDown
    gate=fixtures.Cases.gate
    reserve=fixtures.Cases.reserve
    terminal=fixtures.Cases.terminal
    def test_exact_nine_points_supported_and_guardian_reserved(self):
        for lv in range(3,11):
            selected=tuple((n,1) for n in NODES if n<=lv);self.assertTrue(TalentState(uid(20).hex,'Articuno',2,XP[lv-1],lv,selected,0,lv,None).valid())
        self.assertFalse(TalentState(uid(20).hex,'Articuno',6,3,3,(),2,0,None).valid())
        self.assertFalse(TalentState(uid(20).hex,'Articuno',2,3,3,((3,1),),1,0,None).valid())
    def test_budget_uses_actual_terminal_projection_never_second_award(self):
        self.slot=next(s for s in self.a.slots.values() if s.family=='F028');self.e=dict(slot=self.slot.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,now=100,day=6000,planned=110,species=self.slot.species,realm=self.slot.realm,level=self.slot.level,region=self.slot.region,witness=self.slot.witness)
        self.terminal();p=Profile(uid(20),uid(2),self.slot.realm,2,3,3,2,0,True,True,())
        class Durable(AcceptProfile):
            def acknowledge(self,scope,claim,expected,opaque):return 'b'*64 if opaque is True else None
        x=_XP(self.x,Durable());b=_Budget(x,TalentApproval())
        with self.assertRaises(PermissionError):open_live()
        with self.assertRaises(Refused):_Budget(x,TalentAuthority()).adopt_fresh(p)
        before=b.adopt_fresh(p)
        with self.assertRaises(Refused):b.choose(p.owner,'a'*64,before.revision,3,1)
        one=b.choose(p.owner,'a'*64,before.revision,2,1);self.assertEqual(one.points,1)
        self.assertEqual(b.choose(p.owner,'a'*64,before.revision,2,1),one)
        with self.assertRaises(Refused):b.choose(p.owner,'a'*64,before.revision,2,2)
        two=b.choose(p.owner,'c'*64,one.revision,3,2);self.assertEqual(two.points,0)
        held=x.stage(self.slot.slot,1,p,uid(21));self.assertEqual(held.projection.xp,4)
        with self.assertRaises(Refused):b.apply_xp(p.owner,held.claim,two.revision)
        x.acknowledge(held,True);after=b.apply_xp(p.owner,held.claim,two.revision)
        self.assertEqual((after.xp,after.points,after.choices),(4,0,((2,1),(3,2))))
        self.assertEqual(b.apply_xp(p.owner,held.claim,two.revision),after)
if __name__=='__main__':unittest.main()
