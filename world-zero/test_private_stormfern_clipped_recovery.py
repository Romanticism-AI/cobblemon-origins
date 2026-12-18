from dataclasses import dataclass
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest import TestCase

from gathering_practice_candidate import fenced
from private_stormfern_clipped_recovery import NS,PREFIX,PROOF,RESULT,WEAR,build,body,wrap,write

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

    def pay(self):
        nodes=body()
        fn=nodes.get(f'commit/{self.wear}')
        if not fn:return False
        scratch={}
        beginning=self.wear
        def score(pattern):
            targets={WEAR:self.wear,**scratch}
            target,rule=pattern
            if target not in targets:return False
            if '..' not in rule:return targets[target]==int(rule)
            a,b=rule.split('..');return int(a)<=targets[target]<=int(b)
        for line in nodes['check']+fn[1:]:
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
        self.assertIn('nominal excess 1',f['quote'][1])
        self.assertIn('nominal excess 2',f['quote'][2])
        self.assertIn('/trigger owxsf_service set 3',f['quote'][1])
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
                a=Ordinary(**wrong);before=a.wear,a.qty
                self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),before)
        for w in (1,2):
            with self.subTest(wear=w):
                a=Ordinary(wear=w,qty=2)
                self.assertTrue(a.pay());self.assertEqual((a.wear,a.qty),(12,1))
                self.assertFalse(a.pay());self.assertEqual((a.wear,a.qty),(12,1))

    def test_unrecognized_fixture_writes_nothing(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'candidate.zip'
            with self.assertRaises(ValueError):write(p,b'not exact')
            self.assertFalse(p.exists())

    def test_exact_replacement_keeps_normal_and_gates_identical(self):
        value=os.environ.get('ORIGINS_EXACT_DEFERRED_STORMFERN')
        if not value:self.skipTest('exact retained private input optional')
        raw=Path(value).read_bytes();old=fenced(raw);new=build(raw)
        self.assertEqual({k for k in old if old[k]!=new[k]},{PREFIX+'service/player.mcfunction'})
        self.assertEqual(new.keys()-old.keys(),{PROOF,*{PREFIX+'service/clipped/'+k+'.mcfunction' for k in body()}})
        self.assertIn(b'scoreboard players set #armed owxsf_gate 0',new[PREFIX+'load.mcfunction'])
        with TemporaryDirectory() as d:
            self.assertEqual(write(Path(d)/'one.zip',raw),write(Path(d)/'two.zip',raw))
            self.assertEqual((Path(d)/'one.zip').read_bytes(),(Path(d)/'two.zip').read_bytes())
