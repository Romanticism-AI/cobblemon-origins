from dataclasses import replace
from io import BytesIO
import os
from pathlib import Path
import unittest
from uuid import UUID
from zipfile import ZipFile

from guardian_starter_candidate import BASE, CLASS, MEMBER, ROOT, build, digest, pack
from guardian_starter_policy import Actor, Target, Cooldowns, SKILLS, BRANCHES, XP, decide


class Decisions(unittest.TestCase):
    def setUp(self):
        self.a=Actor(UUID(int=1),UUID(int=2),object(),1<<34,1,6,True,True,True,True,
                     10,45,5,(1,1,1,1),UUID(int=3),False)
        self.t=Target(UUID(int=4),self.a.authority,self.a.tick,self.a.realm,'ally',3,True,True,False,
                      self.a.party,self.a.account,self.a.session)
        self.w=replace(self.t,kind='wild',managed_hostile=True,wild_ownerless=True,focus_free=True)

    def run_intent(self,slot,actor=None,target=None,ready=0):
        return decide(True,slot,actor or self.a,target,ready)

    def test_all_five_intents_follow_canonical_unlock_levels(self):
        self.assertEqual(tuple(s[1] for s in SKILLS.values()),(1,3,6,9,2))
        for slot,(_,lv,_,kind) in SKILLS.items():
            t={'self':None,'ally':self.t,'wild':self.w}[kind]
            profile=replace(self.a,level=lv,xp=XP[lv-1],points=lv-1,branches=(0,0,0,0))
            with self.subTest(slot=slot):
                self.assertIsNotNone(self.run_intent(slot,profile,t))
                if lv>1:
                    lower=replace(profile,level=lv-1,xp=XP[lv-2],points=lv-2)
                    self.assertIsNone(self.run_intent(slot,lower,t))

    def test_every_branch_modifies_only_its_intended_choice(self):
        a=self.a; b=replace(a,branches=(2,2,2,2))
        self.assertEqual(tuple(BRANCHES),(2,4,7,10))
        self.assertEqual((44,36),tuple(self.run_intent(1,x).duration for x in (a,b)))
        self.assertEqual((30,25),tuple(self.run_intent(3,x).mitigation_pct for x in (a,b)))
        self.assertTrue(self.run_intent(3,a).frontal_only)
        self.assertIsNotNone(self.run_intent(2,a,replace(self.t,distance=4)))
        self.assertIsNone(self.run_intent(2,b,replace(self.t,distance=4)))
        self.assertEqual((240,200),tuple(self.run_intent(2,x,self.t).cooldown for x in (a,b)))
        self.assertEqual((40,48),tuple(self.run_intent(4,x,self.t).duration for x in (a,b)))
        self.assertEqual((420,480),tuple(self.run_intent(4,x,self.t).cooldown for x in (a,b)))
        self.assertIsNone(self.run_intent(5,a,replace(self.w,distance=5)))
        self.assertEqual(40,self.run_intent(5,b,replace(self.w,distance=5)).duration)
        self.assertEqual('guardian_reserved_focus',self.run_intent(5,a,self.w).kind)
        self.assertEqual(0,self.run_intent(5,a,self.w).mitigation_pct)

    def test_off_stale_dead_gates_wrong_role_and_phony_points(self):
        self.assertIsNone(decide(False,1,self.a,None,0))
        for change in ({'issued_role':1},{'issued_role':6.0},{'newly_enrolled_guardian':False},
                       {'valid_adventure_grounded':False},{'offhand_shield':False},{'crouched':False},
                       {'guarding':True},{'points':9},{'xp':44},{'branches':(True,1,1,1)},
                       {'level':1,'xp':0,'points':0},{'session':UUID(int=0)},{'realm':4}):
            with self.subTest(change=change):
                self.assertIsNone(self.run_intent(1,replace(self.a,**change)))
        self.assertIsNone(self.run_intent(1,ready=self.a.tick+1))
        self.assertIsNotNone(self.run_intent(1,ready=self.a.tick))
        for realm in (1,2,3):
            self.assertIsNotNone(self.run_intent(1,replace(self.a,realm=realm)))

    def test_protection_requires_live_same_party_explicit_consent_and_sight(self):
        for change in ({'party':UUID(int=5)},{'consenting_to':UUID(int=5)},{'consent_session':UUID(int=5)},
                       {'visible':False},{'active_alive':False},{'guarded':True},{'tick':self.a.tick-1},
                       {'authority':object()},{'realm':2},{'distance':float('nan')},{'distance':10**400},
                       {'distance':4.01},{'entity':self.a.account}):
            with self.subTest(change=change):
                self.assertIsNone(self.run_intent(2,target=replace(self.t,**change)))

    def test_challenge_excludes_boss_tame_busy_peaceful_and_inaccessible_targets(self):
        for change in ({'boss':True},{'in_battle':True},{'focus_free':False},{'wild_ownerless':False},
                       {'managed_hostile':False},{'kind':'ally'},{'distance':5.01},{'visible':False}):
            with self.subTest(change=change):
                self.assertIsNone(self.run_intent(5,target=replace(self.w,**change)))


    def test_cooldown_pending_recheck_replay_and_conservative_quarantine(self):
        guard=Cooldowns(self.a.account)
        t=guard.begin(True,1,self.a,None)
        self.assertIsNotNone(t)
        self.assertIsNone(guard.begin(True,3,self.a,None))
        self.assertFalse(guard.finish(t,replace(self.a,offhand_shield=False),None,'APPLIED'))
        self.assertFalse(guard.finish(t,self.a,None,'UNKNOWN'))
        self.assertTrue(guard.finish(t,self.a,None,'APPLIED'))
        self.assertFalse(guard.finish(t,self.a,None,'APPLIED'))
        self.assertIsNone(guard.begin(True,3,replace(self.a,tick=self.a.tick+19),None))
        another=replace(self.a,tick=self.a.tick+20)
        resumed=guard.begin(True,3,another,None)
        self.assertIsNotNone(resumed)
        self.assertTrue(guard.finish(resumed,another,None,'NO_EFFECT'))
        self.assertIsNone(guard.begin(True,1,replace(self.a,tick=self.a.tick+159),None))
        exact=replace(self.a,tick=self.a.tick+160)
        last=guard.begin(True,1,exact,None)
        self.assertIsNotNone(last)
        self.assertTrue(guard.current(last,exact,None))
        self.assertFalse(guard.finish(last,replace(exact,session=UUID(int=9)),None,'NO_EFFECT'))
        self.assertIsNone(guard.begin(True,1,replace(exact,tick=exact.tick+2000),None))


class ExactClassCandidate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=os.environ.get('ORIGINS_CURRENT_RUNTIME_ZIP')
        if not raw:
            raise unittest.SkipTest('exact runtime fixture is needed for the compiled Class pack')
        cls.raw=Path(raw).read_bytes()
        with ZipFile(BytesIO(cls.raw)) as outer:
            cls.old=outer.read(MEMBER)
            with ZipFile(BytesIO(cls.old)) as z:
                cls.original={n:z.read(n).decode() for n in z.namelist()}

    def test_exact_pack_is_reproducible_narrow_replacement(self):
        self.assertEqual((digest(self.raw),digest(self.old)),(BASE,CLASS))
        self.assertEqual(pack(self.raw),pack(self.raw))
        changed=build(self.raw)
        self.assertEqual({n for n,v in self.original.items() if changed[n]!=v},
          {ROOT+x+'.mcfunction' for x in ('load','operator/disarm','input','menu','status')})
        self.assertEqual([n for n in changed if 'guardian/authority' in n],[ROOT+'guardian/authority.mcfunction'])
        with self.assertRaises(ValueError):
            build(self.raw+b' ')

    def test_real_class_initialization_has_no_legacy_fallback_or_authority_producer(self):
        files=build(self.raw)
        def f(n):return files[ROOT+n+'.mcfunction']
        adopt=f('adopt/6')
        self.assertTrue(adopt.startswith('execute unless function origins_canonical_class:guardian/fresh'))
        for before in ('owzp_class matches 0','owpa_home matches 0','owzc_class matches 1..'):
            self.assertLess(adopt.index(before),adopt.index('scoreboard players set @s owzp_class 6'))
        self.assertIn('scoreboard players operation @s owpa_home = @s owz_realm',adopt)
        self.assertIn('scoreboard players set @s owzp_lv 1',adopt)
        self.assertIn('scoreboard players set @s owzp_xp 0',adopt)
        self.assertIn('scoreboard players set @s owzp_pt 0',adopt)
        self.assertIn('scoreboard players set @s owg6_enrolled 1',adopt)
        self.assertNotIn('effect give',adopt)
        self.assertNotIn(' owg6_gate 1',f('operator/arm'))
        self.assertIn('scoreboard players set #guardian owg6_gate 0',f('load'))
        self.assertIn('owg6_left = @s owg6_leave',f('guardian/authority'))
        self.assertIn('owg6_seen = @s owg6_now',f('guardian/authority'))
        self.assertIn('owg6_enrolled matches 1',f('guardian/profile'))
        self.assertIn('class:court',f('guardian/fresh'))
        for realm in ('articuno','zapdos','moltres'):
            self.assertIn('arrival:pad/'+realm,f('court'))
        self.assertIn('if function origins_canonical_class:guardian/fresh run tellraw',f('menu'))
        self.assertIn('owg6_gate 0',f('operator/disarm'))
        for slot,(name,lv,_,_) in SKILLS.items():
            self.assertIn(f'Slot {slot}: {name}',f('guardian/book'))
        for level,branches in BRANCHES.items():
            self.assertIn(f'owzp_t{level}',f('guardian/book'))
            self.assertTrue(all(title in f('guardian/book') for title,_ in branches))


if __name__=='__main__':
    unittest.main()
