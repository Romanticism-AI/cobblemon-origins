"""Defensive reference interpreter for emitted paid recipes; never a native exploit test."""
from collections import Counter
from io import BytesIO
import os
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

import workshop_paid_delivery as w


class Case:
    def __init__(self,files):
        self.files=files;self.who='alice';self.score={};self.inventory={};self.notes=[]
        self.refused_model=None;self.block_payout=False
        self.receipts=[];self.outputs=[];self.stop_before_cost=False
        for player in ('alice','bob'):
            self.inventory[player]={}
            for objective in ('owrp_1_art','owrp_2_art','owrp_2_alch','owrp_3_black','owrp_3_art'):
                self.score[player,objective]=3
        self.score['#armed','owcpx_gate']=1
        for k in ('articuno','zapdos','moltres'):self.score['#'+k,'owrp_gate']=1

    def who_real(self,v):return self.who if v=='@s' else v
    def sc(self,k):return (self.who_real(k[0]),k[1])
    def set(self,p,o,n):self.score[self.who_real(p),o]=n
    def get(self,p,o):return self.score.get((self.who_real(p),o))
    def add(self,p,o,n):self.set(p,o,(self.get(p,o) or 0)+n)
    @staticmethod
    def stock(text):
        return (int(re.search(r'custom_model_data=(\d+)',text).group(1)),
                int(re.search(r'quality:(\d+)',text).group(1)))
    def actor_stock(self,k):return sum(row[1] for row in self.inventory[self.who].values() if row[0]==k)
    def fill(self,actor,rows):
        self.inventory[actor]={slot:(k,n) for slot,k,n in rows}
    def run(self,actor,path):
        self.who=actor
        return self.proc(path)
    def proc(self,path):
        if path in ('safety/stormfern_reserve','safety/moltres_reserve') or path.startswith('court/'):
            return 1  # unchanged actual reserve/court source is checked separately
        for cmd in self.files[w.P+path+'.mcfunction'].splitlines():
            why=self.cmd(cmd)
            if why is not None:return why
        return 0

    def cmd(self,c,record=False):
        if c.startswith('execute '):
            r=re.match(r'^execute (.+?) run (.+)$',c)
            if not r:raise AssertionError(c)
            cond,child=r.groups()
            pending=None;bits=cond.split()
            while bits:
                if bits[0]=='store':
                    m,kind,score,a,k,*bits=bits
                    if score!='score':raise AssertionError(c)
                    pending=(kind,a,k);continue
                if len(bits)<2:raise AssertionError((c,bits))
                mode,kind,*bits=bits
                if kind=='score':
                    holder,obj,op,*bits=bits
                    val=self.get(holder,obj)
                    if op=='matches':
                        r,*bits=bits
                        if val is None:ok=False
                        elif '..' in r:
                            a,b=r.split('..');ok=(not a or val>=int(a)) and (not b or val<=int(b))
                        else:ok=val==int(r)
                    elif op=='>':
                        who,k,*bits=bits
                        ok=val is not None and self.get(who,k) is not None and val>self.get(who,k)
                    else:raise AssertionError(c)
                elif kind=='function':
                    path,*bits=bits;ok=self.proc(path.split(':',1)[1])>0
                elif kind=='entity':
                    match,*bits=bits
                    ok='Health:0.0f' not in match
                elif kind=='dimension':
                    _,*bits=bits;ok=True
                elif kind=='items':
                    k,who,slot,spec,*bits=bits
                    ok=slot in self.inventory[self.who]
                else:raise AssertionError(c)
                if (mode=='if')!=ok:return None
            if pending:
                kind,a,k=pending
                n=self.cmd(child,True) or 0;self.set(a,k,n if kind=='result' else int(n>0))
                return None
            return self.cmd(child,record)
        if c.startswith('return run '):return self.cmd(c.removeprefix('return run '),True) or 0
        if c.startswith('return '):return int(c.split()[1])
        if c.startswith('function '):
            value=self.proc(c.split(':',1)[1])
            return value if record else None
        if c.startswith('scoreboard players '):
            op,a,k,*bits=c.split()[2:]
            if op=='set':self.set(a,k,int(bits[0]))
            elif op=='add':self.add(a,k,int(bits[0]))
            elif op=='reset':self.score.pop(self.sc((a,k)),None)
            elif op=='get':return self.get(a,k)
            elif op=='operation':
                op,b,z=bits;rhs=self.get(b,z) or 0
                if op=='+=':self.add(a,k,rhs)
                elif op=='-=':self.add(a,k,-rhs)
                elif op=='=':self.set(a,k,rhs)
                else:raise AssertionError(c)
            else:raise AssertionError(c)
            return None
        if c.startswith('clear @s '):
            item,n=c.rsplit(' ',1);key=self.stock(item);n=int(n)
            if n==0:return self.actor_stock(key)
            if self.stop_before_cost:raise InterruptedError('controlled prefix boundary')
            if self.refused_model==key[0]:return 0 if record else None
            before=n
            for slot,(k,count) in list(self.inventory[self.who].items()):
                if n and k==key:
                    remove=min(n,count);n-=remove
                    if count==remove:del self.inventory[self.who][slot]
                    else:self.inventory[self.who][slot]=(k,count-remove)
            self.receipts.append((self.who,key,before-n));return before-n if record else None
        if c.startswith(('give @s ','item replace entity @s ')):
            if self.block_payout:return 0
            new=self.stock(c)
            slot=(c.split()[4] if c.startswith('item ') else next(
                   (i for i in w.SLOTS if i not in self.inventory[self.who]),None))
            if slot is None:raise AssertionError('unexpected nonconservative output')
            self.inventory[self.who][slot]=(new,1)
            self.outputs.append((self.who,new,tuple(self.receipts)))
            return 1 if record else None
        if c.startswith(('tellraw ','title ')):
            self.notes.append(c);return None
        raise AssertionError(c)


class PaidWorkshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env=os.environ.get('ORIGINS_INTEGRATED_WORKSHOP')
        if not env:raise unittest.SkipTest('exact integrated Workshop input required')
        cls.raw=Path(env).read_bytes()
        cls.new=w.build(cls.raw)
        with ZipFile(BytesIO(cls.raw)) as z:cls.old={k:z.read(k).decode() for k in z.namelist()}

    def test_defensive_fail_before_and_after_no_output_on_refused_native_cost(self):
        # Mock an unexpected zero debit from the native result, not a recipe/player exploit procedure.
        path='craft/frostiron_brace/1'
        old,new=Case(self.old),Case(self.new)
        for f in old,new:
            f.fill('alice',[('hotbar.0',(423211,1),1),('hotbar.1',(423214,1),1)])
            f.refused_model=423214
            f.run('alice',path)
        self.assertEqual(len(old.outputs),1)
        self.assertEqual(old.get('alice','owcpx_art_xp'),20)
        self.assertEqual(new.outputs,[])
        self.assertEqual(new.get('alice','owrp_1_art'),3)
        self.assertIsNone(new.get('alice','owcpx_art_xp'))
        # Paid guard covers the later mixed-grade native refusal too.
        path='craft/reedlock_poultice/1'
        pre,post=Case(self.old),Case(self.new)
        for f in pre,post:
            f.fill('alice',[('hotbar.0',(423241,1),2),('hotbar.1',(423231,2),1)])
            f.refused_model=423231
            f.run('alice',path)
        self.assertEqual(len(pre.outputs),1)
        self.assertEqual(len(post.outputs),0)
        self.assertIsNone(post.get('alice','owcpx_alch_xp'))
        self.assertEqual(post.get('alice','owrp_2_alch'),3)

    def test_prefix_stops_before_payment_cannot_emit_item_or_spill(self):
        for path,goods in (
            ('craft/blackglass_rivet/1',[(423233,1,2)]),
            ('sort/stormfern_fiber/2',[(423231,2,1)]),
        ):
            for label,branch in [('old',self.old),('fenced',self.new)]:
                f=Case(branch)
                f.fill('alice',[(w.SLOTS[i],(m,q),n) for i,(m,q,n) in enumerate(goods)])
                f.stop_before_cost=True
                with self.subTest(path=path,label=label),self.assertRaises(InterruptedError):f.run('alice',path)
                self.assertEqual(len(f.outputs),1 if label=='old' else 0)
                self.assertEqual(f.receipts,[])
                self.assertIsNone(f.get('alice','owcpx_black_xp'))

    def test_exact_and_mixed_prices_conserved_all_craft_grades(self):
        prices={
          'frostiron_brace':(423240,[(423211,1),(423214,1)]),
          'stormfern_wrap':(423241,[(423231,2)]),
          'reedlock_poultice':(423242,[(423241,1),(423231,1)]),
          'blackglass_rivet':(423243,[(423233,2)]),
          'cistern_fitting':(423244,[(423243,1),(423233,1)]),
        }
        for key,(output,goods) in prices.items():
            for grade in (1,2,3):
                f=Case(self.new)
                # Mixed realm can spend the higher grade; Articuno exact still requires the selected grade.
                input_grade=grade if key=='frostiron_brace' else min(3,grade+1)
                f.fill('alice',[(w.SLOTS[i],(m,input_grade),n) for i,(m,n) in enumerate(goods)])
                f.run('alice',f'craft/{key}/{grade}')
                self.assertEqual(f.outputs,[('alice',(output,grade),tuple(f.receipts))])
                expected=Counter({(m,input_grade):n for m,n in goods})
                actual=Counter()
                for _,k,n in f.receipts:actual[k]+=n
                self.assertEqual(actual,expected)
                self.assertEqual(sum(actual.values()),2)

    def test_repeated_interleaved_workers_pay_independently_and_first_xp_is_once(self):
        f=Case(self.new)
        f.fill('alice',[('hotbar.0',(423233,1),4)])
        f.fill('bob',[('hotbar.0',(423233,1),4)])
        for u in ('alice','bob','alice','bob','alice','bob'):
            f.run(u,'craft/blackglass_rivet/1')
        self.assertEqual([owner for owner,_,_ in f.outputs],['alice','bob','alice','bob'])
        self.assertEqual([sum(n for owner,_,n in f.receipts if owner==u) for u in ('alice','bob')],[4,4])
        self.assertEqual([f.get(u,'owcpx_black_xp') for u in ('alice','bob')],[24,24])
        self.assertEqual([f.get(u,'owrp_3_black') for u in ('alice','bob')],[5,5])
        for u in ('alice','bob'):
            f.run(u,'conservation/deliver/craft/blackglass_rivet/1')
            f.run(u,'craft_profession/award/blackglass_rivet/1')
        self.assertEqual(len(f.outputs),4)

    def test_all_eight_grade_sorts_replace_one_unit_without_rank_or_xp(self):
        for name,model in (('copper',423233),('stormfern_fiber',423231),
                           ('frostpine_timber',423211),('frostiron_ingot',423214)):
            for grade in (2,3):
                f=Case(self.new)
                for actor in ('alice','bob'):
                    f.fill(actor,[('hotbar.0',(model,grade),1)])
                    f.run(actor,f'sort/{name}/{grade}')
                    f.run(actor,f'sort/{name}/{grade}')
                self.assertEqual([goods for _,goods,_ in f.outputs],[(model,1),(model,1)])
                self.assertEqual(f.receipts,[('alice',(model,grade),1),('bob',(model,grade),1)])
                self.assertFalse(any('owcpx_' in obj and obj.endswith('_xp') for _,obj in f.score))
                self.assertFalse(any(obj.startswith('owrp_rank') for _,obj in f.score))

    def test_capacity_before_order_and_failed_output_never_increments_progress(self):
        f=Case(self.new)
        f.fill('alice',[(slot,(423233,1),64) for slot in w.SLOTS])
        f.run('alice','craft/blackglass_rivet/1')
        self.assertEqual(f.receipts,[])
        f.fill('alice',[('hotbar.0',(423233,1),2)])
        f.block_payout=True
        f.run('alice','craft/blackglass_rivet/1')
        self.assertEqual(sum(n for _,_,n in f.receipts),2)
        self.assertEqual(f.outputs,[])
        self.assertIsNone(f.get('alice','owcpx_black_xp'))
        self.assertEqual(f.get('alice','owrp_3_black'),3)

    def test_repro_and_scope_cost_recipe_unchanged(self):
        self.assertEqual(w.bundle(self.raw),w.bundle(self.raw))
        with self.assertRaises(ValueError):w.bundle(self.raw+b' ')
        for k in self.old:
            if k==w.P+'load.mcfunction' or (k.startswith(w.P+'craft/') and not k.startswith(w.P+'craft/check/')) or k.startswith(w.P+'sort/'):
                continue
            self.assertEqual(self.new[k],self.old[k],k)
        self.assertEqual(sum(k.startswith(w.P+'conservation/deliver/') for k in self.new),23)


if __name__=='__main__':unittest.main()
