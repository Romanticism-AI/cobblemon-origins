"""Bounded reproduction from the emitted first-service functions, not a world test."""
from hashlib import sha256
import re
import unittest
from canonical_starter_contracts import BOOTSTRAP_LEDGER, INPUT, NS, SCOPE, build
from test_canonical_starter_contracts import fixture

def applies(n, span):
    if '..' not in span:
        return n==int(span)
    lo,hi=span.split('..')
    return (not lo or n>=int(lo)) and (not hi or n<=int(hi))

OLD_FINISH={
    'articuno':'a6ca8045db3424cdd01510c26b026b22c64d026a23d781d868cb3dd2ce87b8d7',
    'zapdos':'cea5f0d35bcc7e57fae5347efe051bc2964435a156e9c651a5b82c5c96a3ac62',
    'moltres':'6d9ee567d382ba405fd02e56c852e4a5119443f9858d4ec21a9ebb59f4f9a9c6',
}
PRECHECK='execute unless score @s owz_entry_safe matches ..0 run return run tellraw '
LIVING='execute if entity @s[nbt={Health:0.0f}] run return 0'
class Court:
    def __init__(self, realm, protection, unguarded_control=False, *, health=20, legacy_dispatch=False):
        self.realm=realm
        self.health=health
        self.spot=0
        self.functions=build(fixture())
        key="player/"+realm
        assert self.functions[key].splitlines()[0]==LIVING
        if legacy_dispatch:self.functions[key]=self.functions[key].split("\n",1)[1]
        k='finish/'+realm
        guard,old=self.functions[k].split('\n',1)
        assert guard.startswith(PRECHECK) and 'Wait for sanctuary protection to expire' in guard
        pending,old=old.split('\n',1)
        assert pending.startswith(f'execute unless function {NS}:onboarding/ready/{realm}/3 ')
        assert sha256(old.encode()).hexdigest()==OLD_FINISH[realm], 'unrelated payment commands changed'
        if unguarded_control:self.functions[k]=old
        r,*_,self.wear,self.gain=SCOPE[realm]; self.stage='owxw_r'+str(r)
        self.flags={'#onboard owxw_xp_gate':1,'#armed owca_gate':1,'#armed owpa_gate':1,f'#{realm} owxw_gate':1}
        self.scores={self.wear:0, self.stage:3, BOOTSTRAP_LEDGER:2, 'owzp_xp':2,'owzp_lv':2,'owzp_pt':1,
                     'owpa_home':r,'owz_realm':r,'owzp_class':1,'owz_entry_safe':protection,INPUT:3}
        # Exact issued tool and one authentic Grade 1 (or basic Articuno) offhand part.
        self.stock=1
        self.tool=next(ln.split('weapon.mainhand ',1)[1].split(' run ')[0] for ln in self.functions['finish/'+realm].splitlines() if 'weapon.mainhand' in ln)
        self.part=next(ln.split('weapon.offhand ',1)[1].split(' run ')[0] for ln in self.functions['finish/'+realm].splitlines()
                       if 'weapon.offhand ' in ln and 'run scoreboard players set' in ln)
    def value(self,k):
        if k.startswith('@s '):return self.scores.get(k[3:])
        return self.flags.get(k)
    def condition(self,text):
        if text=='dimension minecraft:overworld':return True
        if text=='entity @s[nbt={Health:0.0f}]':return self.health==0
        if ' if entity @s[x=' in text or text.startswith('entity @s[x='):
            # Interpret the emitted player's physical predicates in this fixture only.
            site=fixture()[self.realm]
            for i,(x,y,z) in enumerate(site['points']):
                pos=(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.9] if loaded {x} {y} {z} '
                     f'if block {x} {y-1} {z} minecraft:{site["floors"][i]} '
                     f'if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air')
                if text.endswith(pos):
                    prefix=text[:-len(pos)].removesuffix(' if ')
                    return self.spot==i and all(self.condition(part) for part in prefix.split(' if ') if part)
            raise AssertionError('unmodeled dispatch location: '+text)
        if ' if ' in text:
            return all(self.condition(part) for part in text.split(' if '))
        if m:=re.fullmatch(r'score (.+) matches ([-0-9.]+)',text):
            n=self.value(m[1]);return n is not None and applies(n,m[2])
        if m:=re.fullmatch(r'score (@s \w+) = (@s \w+)',text):
            a,b=map(self.value,m.groups())
            return a is not None and a==b
        if text.startswith('function '+NS+':onboarding/footing/'):
            # The independent exact-court fixture passed loaded support and body air.
            return text==f'function {NS}:onboarding/footing/{self.realm}/{(3 if self.spot==0 else self.spot)}'
        if text.startswith('function '+NS+':'):
            return bool(self.execute(text.split(':',1)[1]))
        if text.startswith('items entity @s weapon.mainhand '):return text.endswith(' '+self.tool)
        if text.startswith('items entity @s weapon.offhand '):return self.stock>0 and text.endswith(' '+self.part)
        if text.startswith('entity @s[tag=ow'):
            assert text in ('entity @s[tag=owze.issued]','entity @s[tag=owrh.issued2]','entity @s[tag=owrh.issued3]')
            return True
        if text.startswith('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s},scores={'):
            expected=f'entity @s[type=minecraft:player,gamemode=adventure,nbt={{DeathTime:0s}},scores={{owz_realm={self.scores["owz_realm"]},owz_entry_safe=..0}}]'
            assert text==expected, text
            return self.scores['owz_entry_safe']==0
        raise AssertionError('unmodeled authored predicate: '+text)
    def execute(self,name):
        for ln in self.functions[name].splitlines():
            if ln.startswith(('return ','tellraw ')):
                if ln.startswith('return '):return self.return_command(ln)
            elif ln.startswith('execute store success score @s owxw_debit run item modify entity @s weapon.offhand '+NS+':consume_one'):
                assert self.stock==1
                self.stock-=1;self.scores['owxw_debit']=1
            elif m:=re.fullmatch(r'execute (if|unless) (.+?) run (.+)',ln):
                if self.condition(m[2])==(m[1]=='if'):
                    if m[3].startswith('return '):return self.return_command(m[3])
                    if m[3].startswith('function '+NS+':'):self.execute(m[3].split(':',1)[1])
                    else:self.assignment(m[3])
            elif ln.startswith('function '+NS+':'):
                self.execute(ln.split(':',1)[1])
            else:self.assignment(ln)
    def return_command(self,ln):
        if m:=re.fullmatch(r'return (0|1)',ln):
            return int(m[1])
        if ln.startswith('return run function '+NS+':'):
            return self.execute(ln.split(':',1)[1])
        if ln.startswith('return run tellraw '):return 1
        raise AssertionError('unmodeled return: '+ln)
    def assignment(self,ln):
        if ln==f'scoreboard players enable @s {INPUT}':return
        if m:=re.fullmatch(r'scoreboard players (set|add) @s (\w+) (-?\d+)',ln):
            self.scores[m[2]]=int(m[3])+(self.scores.get(m[2],0) if m[1]=='add' else 0)
        elif m:=re.fullmatch(r'scoreboard players operation @s (\w+) (=|\+=) @s (\w+)',ln):
            self.scores[m[1]]=self.scores[m[3]]+(self.scores[m[1]] if m[2]=='+=' else 0)
        else:raise AssertionError('unmodeled authored mutation: '+ln)
    def apply_at_court(self):
        k='finish/'+self.realm
        # Inspect the actual dispatch, not a direct untrusted function invocation.
        line=next(x for x in self.functions['player/'+self.realm].splitlines() if x.endswith('function '+NS+':'+k))
        pos=fixture()[self.realm]['points'][0]
        x,y,z=pos
        assert line==(f'execute if score @s {INPUT} matches 3 if score @s {self.stage} matches 3 '
            f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..0.9] if loaded {x} {y} {z} '
            f'if block {x} {y-1} {z} minecraft:andesite if block {x} {y} {z} minecraft:air '
            f'if block {x} {y+1} {z} minecraft:air run function {NS}:{k}'),line
        self.tick_at(0)
    def tick_at(self, spot):
        self.spot=spot
        self.execute('player/'+self.realm)
        consume_request=f'scoreboard players set @a[scores={{{INPUT}=1..}}] {INPUT} 0'
        assert self.functions['tick'].splitlines()[-1]==consume_request
        if self.scores[INPUT]>0:self.scores[INPUT]=0
    def witness(self):
        return self.stock,self.scores[self.wear],self.scores[self.stage],self.scores[BOOTSTRAP_LEDGER],self.scores['owzp_xp'],self.scores['owzp_lv']

class ProtectedPaymentReproduction(unittest.TestCase):
    def test_exact_emission_exposes_protected_payment_trap_in_all_three_realms(self):
        for realm in SCOPE:
            with self.subTest(realm=realm):
                protected=Court(realm,77,unguarded_control=True)
                protected.apply_at_court()
                self.assertEqual(protected.witness(),(0,protected.gain,4,2,2,2))
                protected.scores['owz_entry_safe']=0
                protected.scores[INPUT]=3
                protected.apply_at_court()
                self.assertEqual(protected.witness(),(0,protected.gain,4,2,2,2))
                clear=Court(realm,0)
                clear.apply_at_court()
                self.assertEqual(clear.witness(),(0,clear.gain,4,3,3,3))

    def test_protected_or_unknown_stock_is_preserved_then_accepts_fresh_expired_input(self):
        for realm in SCOPE:
            for mode in (77,None):
                with self.subTest(realm=realm,active_protection=mode):
                    fix=Court(realm,77)
                    if mode is None:del fix.scores['owz_entry_safe']
                    before=dict(fix.scores)
                    fix.apply_at_court()
                    self.assertEqual(fix.scores,before|{INPUT:0})
                    self.assertEqual(fix.witness(),(1,0,3,2,2,2))
                    fix.scores['owz_entry_safe']=0
                    fix.apply_at_court()
                    self.assertEqual(fix.witness(),(1,0,3,2,2,2))
                    fix.scores[INPUT]=3
                    fix.apply_at_court()
                    self.assertEqual(fix.witness(),(0,fix.gain,4,3,3,3))
                    self.assertEqual(fix.scores[INPUT],0)

    def test_armed_service_does_not_pay_or_close_before_credit_can_be_earned(self):
        for realm in SCOPE:
            with self.subTest(realm=realm):
                trial=Court(realm,0)
                trial.scores[BOOTSTRAP_LEDGER]=1
                trial.apply_at_court()
                self.assertEqual(trial.witness(),(1,0,3,1,2,2))
                trial.scores[BOOTSTRAP_LEDGER]=2
                trial.scores[INPUT]=3
                trial.apply_at_court()
                self.assertEqual(trial.witness(),(0,trial.gain,4,3,3,3))

    def test_armed_route_does_not_skip_a_checkpoint_and_rewalk_does_not_grant_twice(self):
        for realm in SCOPE:
            for spot,stage,old_level,old_points in ((1,1,1,0),(2,2,2,1)):
                with self.subTest(realm=realm,stage=stage):
                    trial=Court(realm,0)
                    trial.scores.update({trial.stage:stage,BOOTSTRAP_LEDGER:stage-1,
                                         'owzp_xp':stage-1,'owzp_lv':old_level,
                                         'owzp_pt':old_points,'owzp_class':0,INPUT:0})
                    before=dict(trial.scores)
                    trial.tick_at(spot)
                    self.assertEqual(trial.scores,before)
                    trial.scores['owzp_class']=1
                    if stage==1:
                        del trial.scores[BOOTSTRAP_LEDGER]  # untouched new profile
                    trial.tick_at(spot)
                    self.assertEqual(trial.scores[trial.stage],stage+1)
                    self.assertEqual(trial.scores[BOOTSTRAP_LEDGER],stage)
                    self.assertEqual(trial.scores['owzp_xp'],stage)
                    self.assertEqual(trial.scores['owzp_pt'],1)
                    # Same point after resetting an unfinished route (new pass).
                    trial.scores[trial.stage]=stage
                    trial.tick_at(spot)
                    self.assertEqual(trial.scores[trial.stage],stage+1)
                    self.assertEqual(trial.scores[BOOTSTRAP_LEDGER],stage)
                    self.assertEqual(trial.scores['owzp_xp'],stage)
                    self.assertEqual(trial.scores['owzp_pt'],1)

    def test_standalone_service_keeps_no_xp_contract_when_adapter_is_off(self):
        for realm in SCOPE:
            with self.subTest(realm=realm):
                trial=Court(realm,0)
                trial.flags['#onboard owxw_xp_gate']=0
                trial.scores[BOOTSTRAP_LEDGER]=1
                trial.apply_at_court()
                self.assertEqual(trial.witness(),(0,trial.gain,4,1,2,2))

    def test_same_tick_lethal_landing_does_not_mutate_route_or_pay(self):
        for realm in SCOPE:
            for spot, old in ((1,1),(2,2),(0,3)):
                with self.subTest(realm=realm, spot=spot):
                    history = Court(realm,0,health=0,legacy_dispatch=True)
                    fixed = Court(realm,0,health=0)
                    for actor in (history,fixed):
                        actor.scores.update({actor.stage:old, BOOTSTRAP_LEDGER:old-1, 'owzp_xp':old-1,
                                             'owzp_lv':1 if old==1 else 2, 'owzp_pt':0 if old==1 else 1,
                                             INPUT:3 if old==3 else 0})
                    before=dict(fixed.scores)
                    history.tick_at(spot)
                    fixed.tick_at(spot)
                    self.assertEqual(fixed.scores,before|{INPUT:0})
                    self.assertEqual(fixed.stock,1)
                    self.assertEqual(history.scores[history.stage],old+1)
                    self.assertEqual(history.scores['owzp_xp'],old)
                    self.assertEqual(history.scores['owzp_pt'],1 if old<=2 else 2)
                    self.assertEqual(history.stock,0 if old==3 else 1)
                    # After ordinary return and expiry, the same visit works.
                    # A queued finish request was reset; opt in again to pay.
                    fixed.health=20
                    if old==3:
                        fixed.tick_at(spot)
                        self.assertEqual(fixed.stock,1)
                        fixed.scores[INPUT]=3
                    fixed.tick_at(spot)
                    self.assertEqual((fixed.scores,fixed.stock),(history.scores,history.stock))

if __name__=='__main__':unittest.main()
