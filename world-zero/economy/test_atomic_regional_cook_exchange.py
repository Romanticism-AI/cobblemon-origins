"""Actual emitted old/new command fixtures: item exchange and cross-save boundary."""
from collections import defaultdict
import os,re,unittest,json
from pathlib import Path
import atomic_regional_cook_exchange as m
from test_regional_cook_linked_commands import Interpreter
from stormfern_usable_repair_reserve import read

class OldInterpreter(Interpreter):
    def __init__(self,raw):
        super().__init__(raw)
        for gate in ('owca_gate','owpa_gate','owxsh_gate','owxsh_cook','owcpx_gate'):self.set('#armed',gate,1)
    def item(self,x):
        if 'origins_seed' in x and 'river_pith' in x:return 1,1,False
        if 'meltwater_cake' in x:return 1,1,True
        return super().item(x)
    def guard(self,p):
        if p=='dimension minecraft:overworld':return True
        if p.startswith('entity @s'):return 'Health:0.0f' not in p
        return super().guard(p)
    def order(self,realm,q,tick):
        if realm!=1:return self.cook(realm,17,q,tick)
        self.advance(tick);self.actor=17;self.set('@s','owxsh_order',1);self.call('origins_private_shore_pith:cook/order')
    def witnessed(self,realm):
        if realm in m.e.BASES:self.set(17,m.e.BASES[realm].WITNESS,17)

class AtomicInterpreter(OldInterpreter):
    def __init__(self,raw):
        super().__init__(raw);self.inv={};self.interrupt_award=False;self.atomic_writes=0
    def add(self,i,realm,q,count,food=False):
        self.inv[self.actor,m.SLOTS[i-1]]=(realm,q,food,count)
    def getslot(self,i):return self.inv.get((self.actor,m.SLOTS[i-1]))
    def guard(self,p):
        x=re.fullmatch(r'items entity @s (\S+) (.+)',p)
        if x:
            actual=self.inv.get((self.actor,x[1]));return actual is not None and (x[2]=='*' or actual[:3]==self.item(x[2]))
        x=re.fullmatch(r'data entity @s Inventory\[\{Slot:(\d+)b,count:(\d+)\}\]',p)
        if x:
            actual=self.getslot(int(x[1])+1);return actual is not None and actual[3]==int(x[2])
        return super().guard(p)
    def call(self,name):
        if self.interrupt_award and (re.search(r':cook/award/\d+$',name) or name=='origins_private_shore_pith:cook/profession/award'):return 0
        return super().call(name)
    def execute(self,x):
        if x.startswith('execute ') and ' run item replace entity @s ' in x:
            cond,body=x[8:].split(' run ',1)
            while cond.startswith(('if ','unless ')):
                mode,cond=cond.split(' ',1);end=re.search(' (?:if |unless |store )',cond);predicate=cond[:end.start()] if end else cond;cond=cond[end.start()+1:] if end else ''
                if self.guard(predicate)!=(mode=='if'):return None
            st=cond.split();self.assert_store(st);w,obj=st[3:5]
            match=re.fullmatch(r'item replace entity @s (\S+) with (.+) 1',body)
            if not match:raise AssertionError(body)
            realm,q,food=self.item(match[2]);self.assert_atomic(food,self.inv.get((self.actor,match[1])),realm,q)
            if self.place:
                self.inv[self.actor,match[1]]=(realm,q,True,1);self.atomic_writes+=1;self.events.append(('atomic-stack-swap',self.actor,realm,q,1))
            self.set(w,obj,int(self.place));return None
        if ' run clear @s ' in x:raise AssertionError('new paid order must not clear inventory')
        return super().execute(x)
    @staticmethod
    def assert_atomic(food,old,realm,q):
        if not food or old!=(realm,q,False,3 if realm==3 else 2):raise AssertionError('non-exact stack exchange')

class AtomicCook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('BASE','REVIEW')
        if not all(os.getenv('ORIGINS_ATOMIC_COOK_'+n) for n in names):raise unittest.SkipTest('exact original and atomic review required')
        cls.base,cls.expected=(Path(os.environ['ORIGINS_ATOMIC_COOK_'+n]).read_bytes() for n in names);cls.raw,cls.proof=m.build(cls.base)

    def test_old_real_paid_functions_loss_after_delivery_or_partial_debit(self):
        for realm in (1,2,3):
            q=1;cost=3 if realm==3 else 2
            with self.subTest(realm=realm):
                old=OldInterpreter(self.base);old.witnessed(realm);old.stock[17,realm,q]=cost;old.place=False;old.order(realm,q,100)
                self.assertEqual(old.stock[17,realm,q],0);self.assertEqual(old.outputs[17,realm,q],0) # actual old debit before failed place
                old=OldInterpreter(self.base);old.witnessed(realm);old.stock[17,realm,q]=cost;old.fail_debit=True;old.order(realm,q,100)
                self.assertEqual(old.stock[17,realm,q],1);self.assertEqual(old.outputs[17,realm,q],0) # actual partial loss fixture
                old=OldInterpreter(self.base);old.witnessed(realm);old.stock[17,realm,q]=cost;old.slot=False;old.order(realm,q,100)
                self.assertEqual(old.stock[17,realm,q],cost);self.assertEqual(old.outputs[17,realm,q],0) # full inventory preflight old refused safely

    def test_all_six_actual_outputs_full_inventory_and_replay(self):
        for realm,qs in ((1,(1,)),(2,(1,2)),(3,(1,2,3))):
            for q in qs:
                with self.subTest(realm=realm,q=q):
                    c=AtomicInterpreter(self.raw);c.witnessed(realm);cost=3 if realm==3 else 2
                    for i in range(1,37):c.add(i,0,0,64)
                    c.add(23,realm,q,cost);c.order(realm,q,100);self.assertEqual(c.getslot(23),(realm,q,True,1));self.assertEqual(c.atomic_writes,1)
                    expected=16 if realm==1 else (4+2*q+6 if realm==2 else 6+2*q+8)
                    self.assertEqual(c.get(17,'owcpx_cook_xp'),expected)
                    c.order(realm,q,101);self.assertEqual(c.atomic_writes,1);self.assertEqual(c.get(17,'owcpx_cook_xp'),expected)
                    self.assertTrue(all(c.getslot(i)==(0,0,False,64) for i in range(1,37) if i!=23))

    def test_failed_write_no_raw_loss_and_no_partial_stack_debit(self):
        for realm in (1,2,3):
            cost=3 if realm==3 else 2;c=AtomicInterpreter(self.raw);c.witnessed(realm);c.add(10,realm,1,cost);c.place=False;c.order(realm,1,100)
            self.assertEqual(c.getslot(10),(realm,1,False,cost));self.assertEqual(c.atomic_writes,0);self.assertEqual(c.get(17,'owcpx_cook_xp'),0)
            c.place=True;c.add(10,realm,1,cost+1);c.add(11,realm,1,1);c.order(realm,1,101);self.assertEqual(c.atomic_writes,0)
            c.add(10,realm,1,cost-1);c.order(realm,1,102);self.assertEqual(c.atomic_writes,0) # split across smaller stacks still refused
            c.add(10,realm,1,cost);c.order(realm,1,103);self.assertEqual(c.atomic_writes,1)

    def test_interruption_after_item_swap_no_item_replay_but_xp_boundary(self):
        c=AtomicInterpreter(self.raw);c.witnessed(3);c.add(1,3,3,3);c.interrupt_award=True;c.order(3,3,100)
        self.assertEqual(c.getslot(1),(3,3,True,1));self.assertEqual(c.get(17,'owcpx_cook_xp'),0);self.assertEqual(c.atomic_writes,1)
        c.interrupt_award=False;c.order(3,3,101);self.assertEqual(c.atomic_writes,1);self.assertEqual(c.get(17,'owcpx_cook_xp'),0)
        # Independent save rollback can restore raw while retaining score XP;
        # explicitly do not claim cross-file restart exactly-once semantics.
        c.add(1,3,3,3);c.order(3,3,102);xp=c.get(17,'owcpx_cook_xp');self.assertEqual(xp,20)
        c.add(1,3,3,3);c.order(3,3,103);self.assertEqual(c.get(17,'owcpx_cook_xp'),xp+12)
        self.assertFalse(self.proof['crossSaveXpCrashAtomic'])

    def test_exact_peer_graph_and_provider_scope(self):
        self.assertEqual(self.raw,self.expected);self.assertEqual(m.e.h(self.raw),'f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197')
        old=read(self.base,m.BASE);new=read(self.raw,m.e.h(self.raw));before=m.cert.c.c.c.manifest(old)
        self.assertEqual({k for k in before if old[m.ROOT+k]!=new[m.ROOT+k]},{m.SHORE,m.SILT,m.SOOT,m.SALVE,m.CHALK});self.assertTrue(self.proof['sequentialCertificateProviderUnchanged'])

if __name__=='__main__':unittest.main()
