from dataclasses import dataclass
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest import TestCase

from gathering_practice_candidate import fenced
from private_stormfern_clipped_recovery import CLOCK,GATES,MAX_TICK,NS,PREFIX,PROOF,Q_DUE,Q_WEAR,RESULT,WEAR,WINDOW,build,body,wrap,write

@dataclass
class Ordinary:
    wear:int=1
    qty:int=1
    exact_grade:int=3
    issued_matching_tool:bool=True
    available_lower:int=0
    valid_court:bool=True
    protection:int=0
    game_health:float=20
    confirmed_prior_service:bool=True
    modifier_succeeded:bool=True
    count_available:bool=True
    now:int=50
    quoted_wear:int|None=None
    due:int|None=None

    def quote(self,send_succeeded=True):
        self.quoted_wear=self.due=None
        if not send_succeeded or self.wear not in (1,2) or not 0<=self.now<=MAX_TICK:return False
        issue=body()[f'issue/{self.wear}']
        self.assert_quote_issue(issue)
        self.quoted_wear=self.wear
        self.due=self.now+WINDOW
        return True

    def assert_quote_issue(self,issue):
        assert 'execute store success score @s '+RESULT+' run tellraw ' in issue[4]
        assert issue[5]==f'execute unless score @s {RESULT} matches 1 run return 0'
        assert issue[6:9]==[
            f'scoreboard players operation @s {Q_DUE} = {CLOCK}',
            f'scoreboard players add @s {Q_DUE} {WINDOW}',
            f'scoreboard players set @s {Q_WEAR} {self.wear}',
        ]

    def pay(self):
        nodes=body()
        fn=nodes.get(f'commit/{self.wear}')
        expected,due=self.quoted_wear,self.due
        self.quoted_wear=self.due=None  # before branching or invoking item checks
        if not fn:
            assert f'function {NS}:service/clipped/forget' in nodes['apply']
            return False
        assert fn[1]==f'execute store result score @s {RESULT} run function {NS}:service/clipped/valid/{self.wear}'
        assert fn[2]==f'function {NS}:service/clipped/forget'
        assert fn[4:6]==[f'execute unless score @s {RESULT} matches 1 run return 0',
                         f'execute unless function {NS}:service/clipped/check run return 0']
        assert nodes['forget']==[f'scoreboard players reset @s {Q_WEAR}',f'scoreboard players reset @s {Q_DUE}']
        assert nodes[f'valid/{self.wear}']==[
            f'execute unless score {CLOCK} matches 0..{MAX_TICK} run return 0',
            f'execute unless score @s {Q_WEAR} matches {self.wear} run return 0',
            f'execute unless score @s {WEAR} matches {self.wear} run return 0',
            f'execute unless score @s {Q_DUE} > {CLOCK} run return 0',
            'return 1',
        ]
        if expected!=self.wear or due is None or self.now>=due or not 0<=self.now<=MAX_TICK:return False
        scratch={}
        beginning=self.wear
        def score(pattern):
            targets={WEAR:self.wear,**scratch}
            target,rule=pattern
            if target not in targets:return False
            if '..' not in rule:return targets[target]==int(rule)
            a,b=rule.split('..');return int(a)<=targets[target]<=int(b)
        for line in nodes['check']+fn[6:]:
            if line in ('return 1',) or 'run tellraw ' in line or line.startswith('tellraw '):continue
            if line.startswith('execute unless function '):
                assert line==f'execute unless function {NS}:court run return 0'
                if not self.valid_court:return False
            elif line.startswith('execute unless entity '):
                assert 'owz_entry_safe=..0' in line
                if self.protection>0:return False
            elif line=='execute if entity @s[nbt={Health:0.0f}] run return 0':
                if self.game_health==0:return False
            elif line.startswith('execute unless score #zapdos') or line.startswith('execute unless score @s owxw_r2'):
                if not self.confirmed_prior_service:return False
            elif line.startswith('execute unless items entity @s weapon.mainhand '):
                if not self.issued_matching_tool:return False
            elif line.startswith('execute unless items entity @s weapon.offhand '):
                assert wrap(3) in line
                if self.exact_grade!=3 or self.qty<1:return False
            elif line.startswith('execute unless score @s '):
                m=re.fullmatch(r'execute unless score @s (\w+) matches ([0-9.]+) run return 0',line)
                assert m,line
                if not score(m.groups()):return False
            elif line.startswith('execute store result ') and ' run clear @s ' in line:
                assert line.endswith(' 0')
                if self.count_available:scratch[RESULT]=self.available_lower
            elif line.startswith('execute store success ') and ' run item modify entity @s weapon.offhand ' in line:
                assert line.endswith(NS+':consume_one')
                scratch[RESULT]=int(self.modifier_succeeded)
                if self.modifier_succeeded:self.qty-=1
            elif line.startswith('scoreboard players set @s '+RESULT+' '):
                scratch[RESULT]=int(line.rsplit(' ',1)[1])
            elif line==f'scoreboard players set @s {WEAR} 12':
                assert beginning in (1,2) and scratch[RESULT]==1
                self.wear=12
            else:raise AssertionError(line)
        return self.wear==12

class PrivateRecovery(TestCase):
    def test_no_stock_output_and_distinct_explicit_quote(self):
        f=body()
        self.assertIn('nominal excess 1',f['issue/1'][4])
        self.assertIn('nominal excess 2',f['issue/2'][4])
        self.assertIn('/trigger owxsf_service set 3',f['issue/1'][4])
        self.assertNotIn('item modify','\n'.join(f['quote']))
        for n in ('commit/1','commit/2'):
            lines=f[n]
            self.assertEqual(lines[-3],f'execute unless score @s {RESULT} matches 1 run return 0')
            self.assertEqual(lines[-2],f'scoreboard players set @s {WEAR} 12')
            self.assertIn('nominal excess '+n[-1]+' unused',lines[-1])
            self.assertEqual(sum('item modify ' in s for s in lines),1)
        for lines in f.values():
            self.assertNotRegex('\n'.join(lines),r'\b(?:give|loot|experience|owzp_xp|summon)\b')
        self.assertNotIn('run return run tellraw','\n'.join(f['check']))

    def test_no_material_wrong_grade_full_wear_failed_debit_and_replay(self):
        for wrong in ({'qty':0},{'exact_grade':1},{'exact_grade':2},{'wear':0},{'wear':3},{'wear':12},
                      {'modifier_succeeded':False},{'issued_matching_tool':False},
                      {'available_lower':1},{'count_available':False},{'valid_court':False},
                      {'protection':5},{'game_health':0},{'confirmed_prior_service':False}):
            with self.subTest(**wrong):
                a=Ordinary();self.assertTrue(a.quote())
                for k,val in wrong.items():setattr(a,k,val)
                before=a.wear,a.qty
                self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),before)
                self.assertEqual((a.quoted_wear,a.due),(None,None))
        for w in (1,2):
            with self.subTest(wear=w):
                a=Ordinary(wear=w,qty=2);self.assertTrue(a.quote())
                self.assertTrue(a.pay());self.assertEqual((a.wear,a.qty),(12,1))
                self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),(12,1))

    def test_direct_changed_expired_or_unemitted_quote_cannot_pay(self):
        a=Ordinary(qty=2)
        self.assertFalse(a.pay())
        self.assertEqual((a.wear,a.qty),(1,2))
        self.assertFalse(a.quote(send_succeeded=False))
        self.assertFalse(a.pay())
        self.assertTrue(a.quote())
        a.wear=2
        self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),(2,2))
        a.wear=1
        self.assertFalse(a.pay()) # mismatch burned prior quote
        self.assertTrue(a.quote())
        a.now+=WINDOW
        self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),(1,2))
        self.assertTrue(a.quote())
        a.modifier_succeeded=False
        self.assertFalse(a.pay())
        a.modifier_succeeded=True
        self.assertFalse(a.pay()) # failed debit burned prior quote
        self.assertEqual((a.wear,a.qty),(1,2))
        self.assertTrue(a.quote())
        self.assertTrue(a.pay());self.assertEqual((a.wear,a.qty),(12,1))

    def test_unrecognized_fixture_writes_nothing(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'candidate.zip'
            with self.assertRaises(ValueError):write(p,b'not exact')
            self.assertFalse(p.exists())

    def test_exact_replacement_keeps_normal_and_gates_identical(self):
        value=os.environ.get('ORIGINS_EXACT_DEFERRED_STORMFERN')
        if not value:self.skipTest('exact retained private input optional')
        raw=Path(value).read_bytes();old=fenced(raw);new=build(raw)
        self.assertEqual({k for k in old if old[k]!=new[k]},{PREFIX+k+'.mcfunction' for k in ('service/player','load','operator/disarm','tick')})
        self.assertEqual(new.keys()-old.keys(),{PROOF,*{PREFIX+'service/clipped/'+k+'.mcfunction' for k in body()}})
        self.assertTrue(new[PREFIX+'load.mcfunction'].startswith(old[PREFIX+'load.mcfunction']))
        self.assertEqual(new[PREFIX+'operator/disarm.mcfunction'].decode().splitlines()[:-3],
                         old[PREFIX+'operator/disarm.mcfunction'].decode().splitlines()[:-1])
        tick=new[PREFIX+'tick.mcfunction'].decode().splitlines(keepends=True)
        additions=[line for line in tick if line.endswith(':service/clipped/reject_pending_closed\n')]
        self.assertEqual(len(additions),len(GATES))
        self.assertEqual(''.join(line for line in tick if line not in additions).encode(),old[PREFIX+'tick.mcfunction'])
        self.assertTrue(all('@a[scores={owxsf_service=2..3}]' in line for line in additions))
        with TemporaryDirectory() as d:
            self.assertEqual(write(Path(d)/'one.zip',raw),write(Path(d)/'two.zip',raw))
            self.assertEqual((Path(d)/'one.zip').read_bytes(),(Path(d)/'two.zip').read_bytes())
