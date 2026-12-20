"""Execute the emitted Zapdos stale/paid-use boundaries without mounting the pack."""
import json
import os
from pathlib import Path
import re
import unittest

import rushwater_field_poultice as m


class FieldUse:
    def __init__(self,files,grade=2,count=1,origin=1,site=1,seen=499,tick=500,left=1,last_left=1,
                 ready=0,speed=False,scope=True,native=True,mutation=None,replacement=False):
        self.data=files;self.grade=grade;self.count=count;self.effect=None
        self.score={(who,key):value for who,key,value in (
            ('@s',m.INPUT,grade),('@s',m.SEEN_SITE,origin),('@s',m.SITE,site),
            ('@s',m.SEEN,seen),('#field',m.CLOCK,tick),('@s',m.LEAVE,left),
            ('@s','owrp_leaves',last_left),('@s',m.DUE,ready))}
        self.speed=speed;self.scope=scope;self.native=native;self.mutation=mutation;self.replacement=replacement

    def pred(self,row):
        if row.startswith('function '):
            key=row.rsplit(':',1)[1]
            return self.scope if key=='scope' else self.run(key)
        if row==m.SPEED:return self.speed
        if row=='items entity @s weapon.offhand *':return self.count>0 or self.replacement
        if mt:=re.fullmatch(r'score (\S+) (\S+) matches (\S+)',row):
            n=self.score.get((mt[1],mt[2]))
            a,sep,b=mt[3].partition('..')
            return n is not None and ((not a or n>=int(a)) and (not b or n<=int(b)) if sep else n==int(a))
        mt=re.fullmatch(r'score (\S+) (\S+) ([=>]) (\S+) (\S+)',row)
        left=self.score.get((mt[1],mt[2]));right=self.score.get((mt[4],mt[5]))
        return left is not None and right is not None and (left==right if mt[3]=='=' else left>right)

    def run(self,k):
        for row in self.data[m.P+k+'.mcfunction'].decode().splitlines():
            if row.startswith('execute '):
                logic=row[8:]
                if logic.startswith('store '):
                    if 'if items entity' in logic:
                        target=re.search(r'@s (\S+) if items entity @s weapon.offhand ',logic)
                        matches=logic.endswith(m.ITEM.get(self.grade,'missing')) and not self.replacement
                        self.score['@s',target[1]]=self.count if matches else 0
                        continue
                    assert logic.endswith('item modify entity @s weapon.offhand origins_professions:consume_one')
                    self.score['@s',m.OK]=int(self.native)
                    if self.native:self.count=max(0,self.count-1) if self.mutation is None else self.mutation
                    continue
                cond,row=logic.split(' run ',1)
                apply=True
                while cond:
                    mode,rest=cond.split(' ',1);split=re.search(' (?:if|unless) ',rest)
                    part,cond=(rest[:split.start()],rest[split.start()+1:]) if split else (rest,'')
                    if self.pred(part)!=(mode=='if'):apply=False;break
                if not apply:continue
            if row.startswith('return '):return row=='return 1'
            if row.startswith('scoreboard players '):
                a=row.split();verb,key=a[2],(a[3],a[4])
                if verb=='set':self.score[key]=int(a[5])
                elif verb in ('add','remove'):self.score[key]+=int(a[5])*(1 if verb=='add' else -1)
                elif verb=='operation':
                    val=self.score[a[6],a[7]]
                    self.score[key]=val if a[5]=='=' else self.score[key]-val
                else:raise AssertionError(row)
            elif row.startswith('effect give '):
                assert row.endswith(' 0 true')
                self.effect=int(row.split()[-3])
            elif not row.startswith('tellraw '):raise AssertionError(row)


@unittest.skipUnless(os.getenv('ORIGINS_POU_FIELD_V8') and os.getenv('ORIGINS_POU_FIELD_GEOMETRY')
                     and os.getenv('ORIGINS_POU_FIELD_ROUTE'),'exact V8 and native signed Rushwater fixtures required')
class PaidDose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=tuple(Path(os.environ[k]).read_bytes() for k in (
            'ORIGINS_POU_FIELD_V8','ORIGINS_POU_FIELD_GEOMETRY','ORIGINS_POU_FIELD_ROUTE'))
        built=m.build(*cls.raw)
        cls.out=m.read(built,m.c.sha(built))

    def test_q2_q3_after_exact_paid_offhand_delta_only(self):
        for q,i in ((2,12),(3,18)):
            for count in (1,7,64):
                s=FieldUse(self.out,grade=q,count=count)
                s.run(f'apply/{q}')
                self.assertEqual((s.count,s.effect,s.score['@s',m.DUE]),(count-1,i,1400))
                s.run(f'apply/{q}')
                self.assertEqual(s.count,count-1)
        for bad in ({'native':False},{'mutation':2},{'mutation':0},{'replacement':True}):
            s=FieldUse(self.out,count=4,**bad);s.run('apply/2')
            self.assertIsNone(s.effect)
            self.assertEqual(s.score['@s',m.DUE],0)
        self.assertNotIn(m.P+'apply/1.mcfunction',self.out)

    def test_wrong_site_or_session_or_speed_and_recovery_never_cost_item(self):
        for bad in ({'origin':2},{'seen':498},{'seen':501},{'left':2},{'scope':False},
                    {'ready':501},{'speed':True},{'grade':1},{'grade':3}):
            s=FieldUse(self.out,count=4,**bad);s.run('apply/2')
            self.assertEqual((s.effect,s.count),(None,4),bad)
        s=FieldUse(self.out,ready=500);s.run('apply/2')
        self.assertEqual(s.effect,12)

    def test_signed_pads_supports_ordinary_peers_unmodified_and_no_active_side_effect(self):
        evidence=m.bind(*self.raw[1:])
        self.assertEqual({key:(v['floor'],v['airLayers']) for key,v in evidence.items()},
                         {name+'/'+lane:('polished_tuff' if lane=='inner' else 'clay',3)
                          for name in m.FEET for lane in ('inner','outer')})
        self.assertTrue(all('origins_professions/function/' not in p for p in self.out))
        proof=json.loads(self.out['origins-rushwater-field-poultice.json'])
        self.assertFalse(proof['active'])
        self.assertEqual(proof['existingRouteEdges'],65)
        self.assertIn(b'owxw_r2=4,owrp_2_alch=1..',self.out[m.P+'profile.mcfunction'])
        self.assertIn(f'score @s {m.SITE} = @s {m.SEEN_SITE}'.encode(),self.out[m.P+'fresh.mcfunction'])
        self.assertNotIn(f'reset * {m.DUE}'.encode(),self.out[m.P+'load.mcfunction'])
        for i in (0,1,2):
            bad=list(self.raw);bad[i]+=b' '
            with self.assertRaises(ValueError):m.build(*bad)


if __name__=='__main__':unittest.main()
