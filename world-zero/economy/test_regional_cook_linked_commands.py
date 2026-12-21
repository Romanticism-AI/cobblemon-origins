"""Execute emitted linked peer claim/payment score commands against bounded fake game facts."""
from collections import defaultdict
from io import BytesIO
import os
from pathlib import Path
import re
from zipfile import ZipFile
import unittest

import regional_cook_expansion as e
import regional_cook_linked_review as linked
from regional_cook_conservation_model import RULES

class Interpreter:
    def __init__(self,raw):
        self.functions={};self.s=defaultdict(int);self.actor=17;self.now=0
        self.leaves={17:1,44:1};self.stock=defaultdict(int);self.outputs=defaultdict(int)
        self.slot=True;self.place=True;self.exact=True;self.fail_debit=False
        self.events=[]
        with ZipFile(BytesIO(raw)) as z:
            for n in z.namelist():
                if not n.endswith('.zip'):continue
                with ZipFile(BytesIO(z.read(n))) as inner:
                    for k in inner.namelist():
                        m=re.fullmatch(r'data/([^/]+)/function/(.+)\.mcfunction',k)
                        if m:
                            key=m[1]+':'+m[2]
                            if key in self.functions:raise AssertionError('duplicate actual function')
                            self.functions[key]=inner.read(k).decode().splitlines()
        for realm,b in e.BASES.items():
            self.set('#site',b.MARKS,1);self.set('#armed',b.G,1);self.set('#armed',b.XP_GATE,1)
        self.set('#armed',e.G,1)
        for site in e.SITES:self.set('#cse_'+site.key,e.COUNT,1)
    def key(self,w,o):return self.actor if w=='@s' else w,o
    def get(self,w,o):return self.s[self.key(w,o)]
    def set(self,w,o,x):self.s[self.key(w,o)]=x
    def guard(self,p):
        if p.startswith('function '):
            name=p[9:]
            # Stub *only* geometry/player admission and exact physical shape;
            # all reciprocal lease guards execute actual emitted commands.
            if name.endswith((':eligible',':eligible/node',':eligible/cook','/eligible',':shape','/shape')):
                return self.exact
            return self.call(name)==1
        if p.startswith('items entity @s '):return not self.slot
        m=re.fullmatch(r'score (\S+) (\w+) matches (-?\d*)(\.\.)?(-?\d*)',p)
        if m:
            w,o,a,span,b=m.groups();n=self.get(w,o)
            return n==int(a+b) if not span else (not a or n>=int(a)) and (not b or n<=int(b))
        m=re.fullmatch(r'score (\S+) (\w+) (=|<|>|<=|>=) (\S+) (\w+)',p)
        if m:
            w,o,op,r,k=m.groups();a=self.get(w,o);b=self.get(r,k)
            return {'=':a==b,'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b}[op]
        raise AssertionError(p)
    def item(self,x):
        realm=2 if 'origins_rushwater' in x else 3 if 'origins_ember_scrape' in x else 0
        if not realm:raise AssertionError(x)
        q=int(re.search(r'quality:(\d)',x)[1]);food='ration:1b' in x or 'crumble:1b' in x
        return realm,q,food
    def execute(self,x):
        if x.startswith('execute '):
            cond,body=x[8:].split(' run ',1)
            while cond.startswith(('if ','unless ')):
                mode,cond=cond.split(' ',1)
                end=re.search(' (?:if |unless |store )',cond)
                predicate=cond[:end.start()] if end else cond
                cond=cond[end.start()+1:] if end else ''
                if self.guard(predicate)!=(mode=='if'):return None
            if cond:
                st=cond.split();self.assert_store(st)
                w,obj=st[3:5]
                realm,q,food=self.item(body);key=self.actor,realm,q
                if body.startswith('clear '):
                    amount=int(body.rsplit(' ',1)[1]);n=self.stock[key]
                    if amount:
                        n=min(amount,n) if not self.fail_debit else amount-1
                        self.stock[key]-=n;self.events.append(('pay',self.actor,realm,q,n))
                elif body.startswith('item replace '):
                    n=int(self.place)
                    if n:
                        (self.outputs if food else self.stock)[key]+=1
                        self.events.append(('food' if food else 'gather',self.actor,realm,q,1))
                else:raise AssertionError(body)
                self.set(w,obj,n);return None
            return self.execute(body)
        if x.startswith('scoreboard players '):
            t=x.split();op=t[2];w=t[3];o=t[4]
            if op=='set':v=int(t[5])
            elif op=='add':v=self.get(w,o)+int(t[5])
            elif op=='remove':v=self.get(w,o)-int(t[5])
            elif op=='reset':v=0
            elif op=='operation':
                a=self.get(w,o);b=self.get(t[6],t[7]);v={'=':lambda:b,'+=':lambda:a+b,'-=':lambda:a-b,'/=':lambda:a//b,'%=':lambda:a%b}[t[5]]()
            else:raise AssertionError(x)
            self.set(w,o,v);return None
        m=re.fullmatch(r'(return run )?function (\S+)',x)
        if m:
            r=self.call(m[2]);return r if m[1] else None
        if x in ('return 0','return 1'):return int(x[-1])
        if x.startswith('return run tellraw'):return 1
        if x.startswith(('tellraw ','title ')):return None
        raise AssertionError(x)
    @staticmethod
    def assert_store(st):
        if st[:3] not in (['store','result','score'],['store','success','score']):raise AssertionError(st)
    def call(self,name):
        if name=='origins_private_shore_pith:cook/profession/derive':return 1
        for line in self.functions[name]:
            r=self.execute(line)
            if r is not None:return r
        return 0
    def advance(self,tick):
        if tick<self.now:raise AssertionError('rewind')
        elapsed=tick-self.now;self.now=tick;self.set('#clock',e.NOW,tick)
        for realm,b in e.BASES.items():
            self.set('#now',b.NOW,tick)
            for obj in (b.WAIT,b.DUE):self.set('#site',obj,max(0,self.get('#site',obj)-elapsed))
            if not self.get('#site',b.DUE) and self.get('#site',b.OWNER):self.call(b.NS+':node/release')
        for s in e.SITES:
            n='#cse_'+s.key
            if self.get(n,e.OWNER) and self.get(n,e.DUE)<=tick:self.call(e.NS+':'+s.key+'/release')
            if self.get(n,e.READY) and self.get(n,e.READY)<=tick:self.set(n,e.READY,0)
    def hit(self,realm,site,actor,tick):
        self.advance(tick);self.actor=actor;self.set('@s','owze_id',actor);self.set('@s','owrp_leaves',self.leaves[actor])
        b=e.BASES[realm]
        prefix=b.NS+':node/take' if site.endswith('_original') else e.NS+':'+site+'/take'
        self.call(prefix)
    def cook(self,realm,actor,grade,tick):
        self.advance(tick);self.actor=actor;b=e.BASES[realm];self.set('@s','owze_id',actor);self.set('@s','owrp_leaves',self.leaves[actor])
        self.set('@s',b.INPUT,grade);self.set('@s',b.ROOM,self.leaves[actor]);self.set('@s',b.SEEN,tick)
        self.call(b.NS+':cook/order/'+str(grade))

@unittest.skipUnless(os.getenv('ORIGINS_COOK_LINKED_REVIEW'),'actual recovered linked peers required')
class Commands(unittest.TestCase):
    def run_realm(self,realm):
        raw=Path(os.environ['ORIGINS_COOK_LINKED_REVIEW']).read_bytes()
        c=Interpreter(raw);r=RULES[realm];old,new,other=r.pools[:3];b=e.BASES[realm]
        c.hit(realm,old,17,100);c.hit(realm,new,17,101)
        self.assertEqual(c.get('#cse_'+new,e.OWNER),0) # actual expansion→original claim fence
        c.hit(realm,new,44,102)
        self.assertEqual(c.get('#cse_'+new,e.OWNER),44)
        t=110
        if realm==3:
            c.hit(realm,old,17,t);c.hit(realm,new,44,t);t+=8
        c.hit(realm,old,17,t);c.hit(realm,new,44,t+1)
        q=len(r.xp)
        self.assertEqual(c.stock[17,realm,q],1);self.assertEqual(c.stock[44,realm,q],1)
        self.assertEqual(c.get(17,b.XP),0);self.assertEqual(c.get(44,b.XP),0)
        c.hit(realm,old,44,t+2);self.assertEqual(c.get('#site',b.OWNER),0)
        c.hit(realm,other,17,t+3)
        c.hit(realm,old,17,t+3+r.cooldown) # old now free; other claim expired, no permanent lock
        self.assertEqual(c.get('#site',b.OWNER),17)
        tick=t+3+r.cooldown+r.lease
        c.hit(realm,new,17,tick);c.hit(realm,old,17,tick+1)
        self.assertEqual(c.get('#site',b.OWNER),0) # actual linked original→expansion fence
        # Complete the new site's current claim; fill enough exact items by actual commands.
        if realm==3:c.hit(realm,new,17,tick+8);tick+=8
        c.place=False;c.hit(realm,new,17,tick+8)
        self.assertEqual(c.stock[17,realm,q],1);self.assertEqual(c.get('#cse_'+new,e.READY),0)
        c.place=True;c.hit(realm,new,17,tick+9);tick+=9
        self.assertEqual(c.stock[17,realm,q],2)
        if realm==3:
            tick+=r.cooldown;c.hit(realm,new,17,tick);c.hit(realm,new,17,tick+8);c.hit(realm,new,17,tick+16);tick+=16
        self.assertEqual(c.stock[17,realm,q],r.cost)
        c.slot=False;c.cook(realm,17,q,tick+1)
        self.assertEqual(c.stock[17,realm,q],r.cost);self.assertEqual(c.get(17,b.XP),0)
        c.slot=True;c.cook(realm,17,q,tick+2)
        self.assertEqual(c.stock[17,realm,q],0);self.assertEqual(c.outputs[17,realm,q],1)
        self.assertEqual(c.get(17,b.XP),r.xp[-1]+r.bonus)
        c.cook(realm,17,q,tick+3);self.assertEqual(c.get(17,b.XP),r.xp[-1]+r.bonus)
        paid=sum(event[-1] for event in c.events if event[0]=='pay' and event[1]==17)
        self.assertEqual(paid,r.cost)
    def test_actual_linked_zapdos_commands(self):self.run_realm(2)
    def test_actual_linked_moltres_commands(self):self.run_realm(3)

if __name__=='__main__':unittest.main()
