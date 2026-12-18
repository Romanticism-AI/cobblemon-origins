from dataclasses import dataclass, replace
from pathlib import Path
import json
import os
import unittest
from private_guard_link import build, NS, COOLDOWN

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

def rehearsal(guardian, allies, *, armed=True, native_applied=True):
    """Independent offline acceptance oracle; no native effects or profile provisioning."""
    eligible=[i for i,p in enumerate(allies) if 1<=p.role<=5 and p.in_scope and p.within
              and p.consent and p.same_life_session and p.resistance==0]
    if not (armed and guardian.role==6 and guardian.legacy and 2<=guardian.level<=10
            and guardian.branch==1 and guardian.stance and guardian.in_scope and guardian.cooldown==0
            and len(eligible)==1 and native_applied):
        return guardian, allies
    return replace(guardian,cooldown=COOLDOWN), tuple(
        replace(p,resistance=40,consent=False) if i==eligible[0] else p for i,p in enumerate(allies))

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
