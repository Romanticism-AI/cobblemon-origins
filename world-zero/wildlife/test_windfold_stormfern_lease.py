"""Exercise current exact emitted pool commands; not a game callback or test provider."""
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

import windfold_stormfern_lease as w


class Scores:
    """Tiny interpretation of the exact generated resource bookkeeping/return paths."""
    def __init__(self,f):
        self.f=f;self.data={};self.name='alice';self.now=100;self.space=True;self.output=[]
        for a,n in (('alice',11),('bob',22)):
            self.data[a,'owrh_id']=n;self.data[a,'owrh_uses2']=12
            self.data[a,'owwf_leave']=0
        for gate in (*w.DEPS,'owxsf_gate'):
            self.data['#armed',gate]=1
        self.data['#windfold','owwf_gate']=1

    def player(self,p):return self.name if p=='@s' else p
    def key(self,t):return self.player(t[0]),t[1]
    def set(self,p,k,v):self.data[self.player(p),k]=v
    def get(self,p,k):return self.data.get((self.player(p),k))
    @staticmethod
    def matches(v,r):
        if v is None:return False
        if '..' not in r:return v==int(r)
        a,b=r.split('..')
        return (not a or v>=int(a)) and (not b or v<=int(b))
    def score(self,t):
        a=self.data.get(self.key(t[:2]))
        if t[2]=='matches':return self.matches(a,t[3])
        b=self.data.get(self.key(t[3:]))
        if a is None or b is None:return False
        return {'=':a==b,'<=':a<=b,'>':a>b}[t[2]]

    def run(self,fn):
        if fn.startswith(w.NS+':'):fn=fn.split(':')[1]
        if fn.startswith('deliver/'):
            if self.space:
                self.output.append((self.name,int(fn.split('/')[1])))
                self.set('@s','owxsf_result',1)
            return 1
        if fn.startswith(('windfold/shape/','eligible','recovering/','claimed/')):return 1
        for line in self.f[w.P+fn+'.mcfunction'].splitlines():
            if (r:=self.line(line)) is not None:return r
        return 0

    def line(self,l):
        if l.startswith('execute store result score #now owxsf_time run time query gametime'):
            self.set('#now','owxsf_time',self.now);return None
        if l.startswith('execute ') and ' run ' in l:
            tests,cmd=l[8:].split(' run ',1);bits=tests.split()
            while bits:
                mode,kind=bits[:2];bits=bits[2:]
                if kind=='score':
                    size=4 if bits[2]=='matches' else 5
                    ok=self.score(bits[:size]);bits=bits[size:]
                elif kind=='entity':
                    ok='Health:0.0f' not in bits[0];bits=bits[1:]
                elif kind=='function':
                    ok=self.run(bits[0])>0;bits=bits[1:]
                elif kind in ('items','dimension'):
                    ok=True;bits=[]
                else:raise AssertionError(tests)
                if (mode=='if')!=ok:return None
            return self.line(cmd)
        if l.startswith('return run '):
            return self.line(l[11:]) or 0
        if l.startswith('return '):return int(l[7:])
        if l.startswith('function '):
            self.run(l[9:]);return None
        if l.startswith('scoreboard players '):
            op,p,k,*tail=l.split()[2:]
            v=self.get(p,k) or 0
            if op=='reset':
                if p=='*':
                    for key in [key for key in self.data if key[1]==k]:
                        del self.data[key]
                else:
                    self.data.pop((self.player(p),k),None)
            elif op=='set':self.set(p,k,int(tail[0]))
            elif op=='add':self.set(p,k,v+int(tail[0]))
            elif op=='remove':self.set(p,k,v-int(tail[0]))
            elif op=='operation':
                sign,other,otherkey=tail;right=self.get(other,otherkey) or 0
                self.set(p,k,{'=':right,'-=':v-right}[sign])
            else:raise AssertionError(l)
        return None

    def click(self,actor,pool,tick,alternate,proof=True):
        self.name=actor;self.now=tick
        if alternate:
            if proof:
                self.set('@s','owwf_seen',tick)
                self.set('@s','owwf_cap',dict(shelf=1,clay=2,bank=3)[pool])
            self.run('windfold/poll/'+pool)
        else:
            self.set('#now','owxsf_time',tick)
            self.run('windfold/refresh/'+pool)
            self.run('hit/'+pool)


class Windfold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terrain=Path(os.environ['ORIGINS_WINDFOLD_SURVEY_ZIP'])
        cls.stock=Path(os.environ['ORIGINS_CANONICAL_STORMFERN']).read_bytes()
        cls.survey=(w.WORLD/'qa/evidence/Windfold-Stormfern-Survey-Offline.json').read_bytes()
        cls.f=w.build(cls.stock,cls.terrain,cls.survey)

    def test_three_exact_close_cells_and_old_survey_cannot_substitute(self):
        rows=w.terrain_witness(self.terrain,self.survey)
        self.assertEqual([r['close']['eyeTargetDistance'] for r in rows],[2.510,2.302,2.240])
        self.assertTrue(all(r['survey']['eyeTargetDistance']>4 and len(r['dryCloseSpur'])==4 for r in rows))
        for r in rows:
            f=self.f[w.P+'windfold/poll/'+r['pool']+'.mcfunction']
            x,y,z=r['close']['feet']; a,b,c=r['survey']['feet']
            self.assertIn(f'@s[x={x+.5},y={y},z={z+.5},distance=..0.30',f)
            self.assertNotIn(f'@s[x={a+.5},y={b},z={c+.5},',f)

    def test_all_three_aliases_reserve_old_stock_and_cooldown_without_old_marker(self):
        for pool,*_ in w.SITES:
            with self.subTest(pool=pool):
                y=Scores(self.f); holder='#sf_'+pool
                y.click('alice',pool,100,True)
                self.assertEqual((y.get(holder,'owxsf_owner'),y.get('alice','owrh_uses2')),(11,11))
                y.click('alice',pool,108,False)
                y.click('bob',pool,108,False)
                self.assertEqual((y.get(holder,'owxsf_hits'),y.get('bob','owrh_uses2')),(1,12))
                y.click('alice',pool,108,True)
                y.click('alice',pool,116,True)
                self.assertEqual(y.output,[('alice',3)])
                self.assertEqual(y.get(holder,'owxsf_ready'),616)
                self.assertEqual(y.get('alice','owrh_uses2'),9)
                y.click('bob',pool,615,False)
                self.assertEqual(y.get('bob','owrh_uses2'),12)
                y.click('bob',pool,616,True)  # no old node refresh at this boundary
                self.assertEqual((y.get(holder,'owxsf_owner'),y.get('bob','owrh_uses2')),(22,11))

    def test_old_reserves_new_rejoin_and_no_full_slot_spend(self):
        y=Scores(self.f); p='shelf';h='#sf_shelf'
        y.click('alice',p,100,False)
        y.click('bob',p,108,True)
        y.click('alice',p,108,True)
        self.assertEqual((y.get(h,'owxsf_hits'),y.get('bob','owrh_uses2')),(1,12))
        y.click('bob',p,200,True)
        y.set('bob','owwf_leave',1)
        y.click('bob',p,208,True)
        self.assertEqual((y.get(h,'owxsf_hits'),y.get('bob','owrh_uses2')),(1,11))
        y.click('alice',p,300,True)
        y.click('alice',p,316,True)  # missed timing window
        y.space=False
        y.click('alice',p,327,True)
        self.assertEqual(y.output,[])
        self.assertEqual((y.get(h,'owxsf_ready'),y.get(h,'owxsf_hits'),y.get('alice','owrh_uses2')),(0,2,9))
        y.space=True
        y.click('alice',p,328,True)
        self.assertEqual(y.output,[('alice',2)])

    def test_stale_replayed_and_disabled_ticket_refuse(self):
        y=Scores(self.f)
        y.click('alice','clay',100,True,proof=False)
        y.name='alice';y.set('@s','owwf_cap',2);y.set('@s','owwf_seen',99)
        y.click('alice','clay',100,True,proof=False)
        self.assertIsNone(y.get('alice','owwf_cap'))
        y.set('#windfold','owwf_gate',0)
        y.click('alice','clay',100,True)
        self.assertEqual(y.get('alice','owrh_uses2'),12)
        y.set('#windfold','owwf_gate',1)
        y.click('alice','clay',100,True)
        y.click('alice','clay',108,True,proof=False)
        self.assertEqual(y.get('alice','owrh_uses2'),11)

    def test_optional_repro_and_no_second_delivery_plant_or_marker(self):
        self.assertEqual(w.bundle(self.stock,self.terrain,self.survey),w.bundle(self.stock,self.terrain,self.survey))
        with self.assertRaises(ValueError):w.build(self.stock+b' ',self.terrain,self.survey)
        with self.assertRaises(ValueError):w.build(self.stock,self.terrain,self.survey+b' ')
        from io import BytesIO
        with ZipFile(BytesIO(self.stock)) as z:
            for n in ('deliver/1','deliver/2','deliver/3','wear','tick','operator/arm','plant/overworld'):
                key=w.P+n+'.mcfunction'
                self.assertEqual(z.read(key),self.f[key].encode())
        new='\n'.join(v for k,v in self.f.items() if k.startswith(w.P+'windfold/'))
        self.assertNotIn('summon ',new)
        self.assertNotIn('setblock ',new)
        self.assertNotIn('give @s ',new)
        self.assertNotIn('owrh_uses2 1',new)
        self.assertNotIn('set #windfold owwf_gate 1',new)


if __name__=='__main__':unittest.main()
