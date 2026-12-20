"""Exact paid-resource math and read-only native Blackglass scoreboard queries."""
from itertools import product
import json
import os
from pathlib import Path
import re
import unittest

import blackglass_survey_chalk as m


class Report:
    """Simulate the emitted state-read predicates, not a native client."""
    def __init__(self,pack,shape,clock,due,owner,lease):
        self.files=pack;self.shape=shape
        self.s={(f'#{name}',obj):value for name in m.FACE for obj,value in
                (('owxb_due',due),('owxb_owner',owner),('owxb_lease',lease)) if value is not None}
        self.s['#local',m.T]=clock

    def pred(self,cond):
        if cond.startswith('function '):return self.shape
        hit=re.fullmatch(r'score (\S+) (\S+) matches (\S+)',cond)
        if hit:
            v=self.s.get((hit[1],hit[2]))
            if v is None:return False
            l,_,r=hit[3].partition('..')
            return v>=int(l) and (not r or v<=int(r))
        hit=re.fullmatch(r'score (\S+) (\S+) > (\S+) (\S+)',cond)
        a,b=self.s.get((hit[1],hit[2])),self.s.get((hit[3],hit[4]))
        return a is not None and b is not None and a>b

    def read(self,name):
        for line in self.files[m.P+'read/'+name+'.mcfunction'].decode().splitlines():
            if line.startswith('execute '):
                cond,line=line[8:].split(' run ',1)
                run=True
                while cond:
                    mode,rest=cond.split(' ',1)
                    split=re.search(' (?:if|unless) ',rest)
                    pred,cond=(rest[:split.start()],rest[split.start()+1:]) if split else (rest,'')
                    if self.pred(pred)!=(mode=='if'):run=False;break
                if not run:continue
            returned=line.startswith('return')
            if 'scoreboard players set' in line:
                self.s['@s',m.STATE]=int(line.rsplit(' ',1)[1])
            if returned:break
        return self.s['@s',m.STATE]


def emitted_payment(files,pith,copper,available=True):
    """Actual preflight and debit commands with a single simulated valid slot."""
    stock={m.CAPS:pith,**{m.COPPER[q]:copper[q-1] for q in (1,2,3)}}
    score={m.SLOT:0,m.PAID:0,m.AT:1,m.INPUT:1}
    lines=files[m.P+'craft.mcfunction'].decode().splitlines()
    for line in lines:
        if line.startswith('execute if score @s '+m.SLOT):
            if available:score[m.SLOT]=1
        elif line.startswith('execute unless score '):
            obj,span=re.search(r'score @s (\S+) matches (\S+)',line).groups()
            low,delim,high=span.partition('..')
            if not (score[obj]>=int(low) and (not high or score[obj]<=int(high)) and
                    (delim or score[obj]==int(low))):break
        elif line.startswith('scoreboard players set '):
            p=line.split();score[p[4]]=int(p[5])
        elif line.startswith('scoreboard players operation '):
            p=line.split();score[p[4]]=(score[p[4]] if p[5]=='+=' else 0)+score[p[7]]
        elif 'run clear @s' in line:
            obj,key,n=re.fullmatch(r'execute store result score @s (\S+) run clear @s (.*) (\d+)',line).groups()
            v=min(stock[key],int(n)) if n!='0' else stock[key]
            if n!='0':stock[key]-=v
            score[obj]=v
        elif line=='function '+m.NS+':deliver':
            assert score[m.PAID]==1;return stock,True
    return stock,False


@unittest.skipUnless(os.getenv('ORIGINS_CHALK_V8') and os.getenv('ORIGINS_CHALK_SOOTCAP'),'exact source peers required')
class Chalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=Path(os.environ['ORIGINS_CHALK_V8']).read_bytes()
        cls.cook=Path(os.environ['ORIGINS_CHALK_SOOTCAP']).read_bytes()
        raw,peer=m.build(cls.cook,cls.base)
        cls.out=m.read(raw,m.comp.sha(raw));cls.peer=m.read(peer,m.comp.sha(peer))
        cls.old=m.read(cls.cook,m.COOK_PIN)

    def test_exact_stock_report_cooldown_contention_missing_shape_and_stale_metadata(self):
        for shape,due,owner,lease in product((False,True),(None,0,80,100,110),(None,0,2),(None,0,88,100,101)):
            want=(0 if not shape or due is None or owner is None else 2 if due>100 else
                  0 if owner and lease is None else 3 if owner and lease>100 else 1)
            for name in m.FACE:
                self.assertEqual(want,Report(self.out,shape,100,due,owner,lease).read(name))

    def test_actual_paid_grade_counts_leave_cook_and_repair_budget(self):
        for pith,c,room in product(range(7),product(range(4),repeat=3),(False,True)):
            before={m.CAPS:pith,**{m.COPPER[q]:c[q-1] for q in (1,2,3)}}
            after,paid=emitted_payment(self.out,pith,c,room)
            want=room and pith>=4 and c[0]>=1 and sum(c)>=4
            self.assertEqual(want,paid)
            if want:before[m.CAPS]-=1;before[m.COPPER[1]]-=1
            self.assertEqual(before,after)
        source=self.out[m.P+'craft.mcfunction'].decode()
        self.assertLess(source.index(':deliver'),source.index(':xp'))
        self.assertEqual(source.count('run clear @s '+m.CAPS+' 1'),1)

    def test_only_peer_meta_and_private_read_no_native_stock_mutations(self):
        self.assertEqual({k for k in self.old if self.old[k]!=self.peer[k]},{m.COOK_INFO})
        info=json.loads(self.out['origins-blackglass-survey-chalk.json'])
        input_manifest=json.loads(m.read(self.base,m.V8_PIN)['Compatibility-Proof.json'])['members']
        self.assertEqual(json.loads(self.peer[m.COOK_INFO])['sources'],{
            'workshop':input_manifest[m.comp.NAMES['workshop']],
            'articunoCookCurve':input_manifest[m.comp.NAMES['cook']]})
        self.assertFalse(info['active'])
        for path,raw in self.out.items():
            if path.endswith('.mcfunction'):
                self.assertNotRegex(raw.decode(),r'(?m)(?:scoreboard players (?:set|add|operation).*\bowxb_|\b(?:summon|setblock|force?load|effect give)\b)')
        use=self.out[m.P+'pay.mcfunction'].decode()
        self.assertLess(use.index(':consume_one'),use.index(f'@s {m.DUE} = #local'))
        self.assertLess(use.index('if items entity @s weapon.offhand * run return 0'),use.index('add @s '+m.DUE))
        show=self.out[m.P+'show.mcfunction'].decode()
        self.assertIn(f'{m.DUR} = @s owrp_leaves',show)
        self.assertNotIn(f'{m.LEFT} = @s owrp_leaves',show)
        self.assertIn(f'score @s {m.DUE} > #local {m.T}',show)
        with self.assertRaises(ValueError):m.build(self.cook+b' ',self.base)
        with self.assertRaises(ValueError):m.build(self.cook,self.base+b' ')


if __name__=='__main__':unittest.main()
