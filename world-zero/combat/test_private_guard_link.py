from dataclasses import dataclass, replace
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import json
import os
import unittest
from private_guard_link import build, write, NS, COOLDOWN

@dataclass(frozen=True)
class Player:
    role:int=1
    legacy:bool=False
    level:int=2
    branch:int=1
    stance:bool=True
    in_scope:bool=True
    within:bool=True
    consent:bool=True
    same_life_session:bool=True
    resistance:int=0
    cooldown:int=0
    requested:int=0

def rehearsal(guardian, allies, *, armed=True, native_applied=True):
    """Independent offline acceptance oracle; no native effects or profile provisioning."""
    eligible=[i for i,p in enumerate(allies) if 1<=p.role<=5 and p.in_scope and p.within
              and p.consent and p.requested!=2 and p.same_life_session and p.resistance==0]
    if not (armed and guardian.role==6 and guardian.legacy and 2<=guardian.level<=10
            and guardian.branch==1 and guardian.stance and guardian.in_scope and guardian.cooldown==0
            and len(eligible)==1 and native_applied):
        return guardian, allies
    return replace(guardian,cooldown=COOLDOWN), tuple(
        replace(p,resistance=40,consent=False) if i==eligible[0] else p for i,p in enumerate(allies))

def consent_batch(order, people):
    """One simulated tick; order affects casts, but never acceptance of withdrawals."""
    slots={key:replace(people[key],consent=False) if people[key].requested==2 else people[key]
           for key in order}
    for key in order:
        person=slots[key]
        if person.in_scope and person.requested==1 and 1<=person.role<=5:
            slots[key]=replace(person,consent=True)
    for key in order:
        if slots[key].requested!=3:
            continue
        peers=[n for n in order if n!=key]
        caster,others=rehearsal(slots[key],tuple(slots[n] for n in peers))
        slots.update(zip(peers,others))
        slots[key]=caster
    return {key:replace(person,requested=0) for key,person in slots.items()}

class GuardLink(unittest.TestCase):
    def setUp(self):
        self.guard=Player(role=6,legacy=True)
        self.ally=Player()
    def test_positive_no_self_or_progression_and_recast(self):
        guard,allies=rehearsal(self.guard,(self.ally,))
        self.assertEqual(guard,replace(self.guard,cooldown=240))
        self.assertEqual(allies,(replace(self.ally,resistance=40,consent=False),))
        renewed=(replace(self.ally,resistance=0,consent=True),)
        self.assertEqual(rehearsal(guard,renewed),(guard,renewed))
        rested=replace(guard,cooldown=0)
        expired=(replace(allies[0],resistance=0),)
        self.assertEqual(rehearsal(rested,expired),(rested,expired))
        self.assertEqual(rehearsal(rested,renewed),(guard,allies))
    def test_negatives_no_mutation(self):
        for change in ({'role':1},{'legacy':False},{'level':1},{'branch':2},{'stance':False},
                       {'in_scope':False},{'cooldown':1}):
            guard=replace(self.guard,**change)
            self.assertEqual(rehearsal(guard,(self.ally,)),(guard,(self.ally,)))
        for change in ({'role':6},{'consent':False},{'in_scope':False},{'within':False},
                       {'same_life_session':False},{'resistance':1},{'resistance':80}):
            ally=replace(self.ally,**change)
            self.assertEqual(rehearsal(self.guard,(ally,)),(self.guard,(ally,)))
        for allies in ((),(self.ally,self.ally)):
            self.assertEqual(rehearsal(self.guard,allies),(self.guard,allies))
        for switch in ({'armed':False},{'native_applied':False}):
            self.assertEqual(rehearsal(self.guard,(self.ally,),**switch),(self.guard,(self.ally,)))
    def test_same_tick_withdrawal_precedes_cast_in_both_orders(self):
        participants={'caster':replace(self.guard,requested=3),
                      'ally':replace(self.ally,requested=2)}
        for order in (('caster','ally'),('ally','caster')):
            with self.subTest(order=order):
                r=consent_batch(order,participants)
                self.assertEqual(r['caster'].cooldown,0)
                self.assertEqual(r['ally'].resistance,0)
                self.assertFalse(r['ally'].consent)
        # Direct recipient validation must veto a queued withdrawal even if
        # a caller skips the normal tick's arbitration.
        self.assertEqual(rehearsal(self.guard,(participants['ally'],)),
                         (self.guard,(participants['ally'],)))

    def test_same_tick_opt_in_resolves_before_cast_but_not_ambiguity(self):
        participants={'caster':replace(self.guard,requested=3),
                      'ally':replace(self.ally,requested=1,consent=False)}
        for order in (('caster','ally'),('ally','caster')):
            r=consent_batch(order,participants)
            self.assertEqual(r['caster'].cooldown,COOLDOWN)
            self.assertEqual(r['ally'].resistance,40)
            self.assertFalse(r['ally'].consent)
        participants['other']=replace(self.ally,requested=1,consent=False)
        r=consent_batch(tuple(participants),participants)
        self.assertEqual(r['caster'].cooldown,0)
        self.assertTrue(all(r[n].consent and r[n].resistance==0 for n in ('ally','other')))

    @unittest.skipUnless('GUARD_LINK_EXACT_PROOF' in os.environ,'exact court artifact not supplied')
    def test_compiler_fail_closed_and_effect_order(self):
        proof=Path(os.environ['GUARD_LINK_EXACT_PROOF'])
        files=build(proof)
        with self.assertRaisesRegex(ValueError,'exact reviewed'):
            build(Path(__file__))
        def f(name):
            return files[f'data/{NS}/function/{name}.mcfunction']
        self.assertIn('scoreboard players set #armed owgl_gate 0',f('load'))
        self.assertIn('owzp_class matches 6',f('caster'))
        self.assertIn('origins_canonical_talents:eligible',f('caster'))
        self.assertIn('owzp_t2 matches 1',f('caster'))
        self.assertIn('owgl_optleft = @s owgl_leave',f('recipient'))
        self.assertIn('owgl_optdeath = @s owgl_death',f('recipient'))
        self.assertIn('active_effects[{id:"minecraft:resistance"}]',f('recipient'))
        withdrawal='@a[scores={owgl_use=2}]'
        volunteering='@a[scores={owgl_use=1}]'
        self.assertLess(f('tick').index(':clear'),f('tick').index(withdrawal))
        self.assertLess(f('tick').index(withdrawal),f('tick').index(volunteering))
        self.assertLess(f('tick').index(volunteering),f('tick').index(':player'))
        self.assertNotIn('owgl_use matches 1',f('player'))
        self.assertLess(f('recipient').index('owgl_use matches 2'),
                        f('recipient').index('owgl_consent matches 1'))
        with TemporaryDirectory() as tmp:
            historic=Path(tmp)/'historical.zip'
            write(proof,historic,historical_replay=True)
            self.assertEqual(sha256(historic.read_bytes()).hexdigest(),
                 '4fc2280df88eea19da4e0fb7d918b4c48b32229b7f3012254bfee7e0bc2fc3a4')

        self.assertLess(f('apply').index(':recipient'),f('apply').index('effect give'))
        self.assertLess(f('apply').index('unless score #applied'),f('apply').index('reset @s owgl_consent'))
        self.assertLess(f('cast').index('unless score #applied'),f('cast').index('set @s owgl_cool 240'))
        predicate=json.loads(files[f'data/{NS}/predicate/stance.json'])
        self.assertTrue(predicate['predicate']['flags']['is_sneaking'])
        self.assertEqual(predicate['predicate']['equipment']['offhand']['items'],'minecraft:shield')
        all_commands='\n'.join(v for k,v in files.items() if k.endswith('.mcfunction'))
        self.assertEqual(all_commands.count('effect give '),1)
        for prohibited in ('give @s minecraft:shield','scoreboard players set @s owzp','xp add','damage '):
            self.assertNotIn(prohibited,all_commands)
