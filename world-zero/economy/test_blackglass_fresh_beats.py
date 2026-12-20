import os
from pathlib import Path
import re
import unittest
from collections import defaultdict

import blackglass_fresh_beats as m


class Commands:
    """Narrow interpreter of the actual emitted hit/settlement bodies."""
    def __init__(self,files,site):
        self.f=files;self.site=site;self.a='#'+site;self.actor=31
        self.s=defaultdict(int);self.leaves=defaultdict(int)
        for k in ('owpa_gate','owca_gate','owxt_gate','owxb_gate'):self.set('#armed',k,1)
        self.set('@s','owrh_uses3',12)
        self.place=True;self.outputs=[];self.xp=0
        self.run('release/'+site)

    def key(self,w,o):return (self.actor if w=='@s' else w,o)
    def get(self,w,o):return self.s[self.key(w,o)]
    def set(self,w,o,n):self.s[self.key(w,o)]=n

    def guard(self,x):
        if x.startswith('function '):return True
        if x.startswith('items entity @s '):return True
        p=re.fullmatch(r'score (\S+) (\w+) (matches (-?\d*)(\.\.)?(-?\d*)|([=<>]) (\S+) (\w+))',x)
        if not p:raise AssertionError(x)
        owner,obj,_,a,interval,b,operator,w2,k=p.groups()
        n=self.get(owner,obj)
        if operator:return {'=':n==self.get(w2,k),'>':n>self.get(w2,k),'<':n<self.get(w2,k)}[operator]
        if not interval:return n==int(a+b)
        return (not a or n>=int(a)) and (not b or n<=int(b))

    def command(self,x):
        if x.startswith('execute '):
            cond,x=x[8:].split(' run ',1)
            while cond.startswith(('if ','unless ')):
                mode,cond=cond.split(' ',1)
                end=re.search(' (?:if |unless )',cond)
                pred=cond[:end.start()] if end else cond
                cond=cond[end.start()+1:] if end else ''
                if self.guard(pred)!=(mode=='if'):return False
            if cond:raise AssertionError(cond)
            return self.command(x)
        if x.startswith('scoreboard players '):
            t=x.split();op=t[2];w=t[3];o=t[4];n=self.get(w,o)
            if op=='set':n=int(t[-1])
            elif op=='add':n+=int(t[-1])
            elif op=='remove':n-=int(t[-1])
            elif op=='operation':
                right=self.get(t[6],t[7])
                n={'=':right,'-=':n-right,'+=':n+right}[t[5]]
            else:raise AssertionError(x)
            self.set(w,o,n);return False
        p=re.fullmatch(r'(return run )?function '+m.NS+r':(\S+)',x)
        if p:
            dest=p[2]
            if dest.startswith('deliver/'):
                if self.place:
                    self.outputs.append((self.actor,int(dest.rsplit('/',1)[1])))
                    self.set('@s','owxb_placed',1)
            elif dest=='profession/award':
                self.xp+=1
            elif not dest.startswith(('recovering/','claimed/')):self.run(dest)
            return bool(p[1])
        if x.startswith('return '):return True
        if x.startswith(('tellraw ','title ')):return False
        raise AssertionError(x)

    def run(self,key):
        for line in self.f[m.F+key+'.mcfunction'].decode().splitlines():
            if self.command(line):break

    def hit(self,actor,phys,delay=0):
        self.actor=actor
        self.set('@s','owrh_id',actor);self.set('@s',m.LEAVES,self.leaves[actor])
        if not self.get('@s','owrh_uses3'):self.set('@s','owrh_uses3',12)
        self.set('#global',m.CLOCK,phys+delay);self.set('#global',m.EVENT,phys);self.set('#global',m.AGE,delay)
        self.run('hit/'+self.site)


@unittest.skipUnless(os.getenv('ORIGINS_BLACKGLASS_PACK'),'exact V5/V7 source is required')
class FreshBeats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_BLACKGLASS_PACK']).read_bytes()
        cls.old=m.read(cls.raw,m.PIN)
        cls.result=m.build(cls.raw)
        cls.f=m.read(cls.result,'010a77eb5a7490004026d346c2d53d8d657dae5014831bce8177638bd977668d')

    def test_reproduces_unreliable_old_cues_and_owner_only_new_cues(self):
        no_cue=[];only_at_last=[]
        for residue in range(10):
            visible=[x for x in range(8,15) if (residue+x)%10==0]
            if not visible:no_cue.append(residue)
            if visible==[14]:only_at_last.append(residue)
        self.assertEqual(no_cue,[3,4,5])
        self.assertEqual(only_at_last,[6])
        for site in m.SITES:
            node=self.f[m.F+'node/'+site+'.mcfunction'].decode()
            old=self.old[m.F+'node/'+site+'.mcfunction'].decode()
            self.assertIn('owxb_phase matches 0 if score #'+site+' owxb_owner matches 1',old)
            white=[x for x in node.splitlines() if 'particle minecraft:crit' in x]
            self.assertEqual([int(re.search(r'owxb_delta matches (\d+)',x)[1]) for x in white],[8,11,13])
            self.assertTrue(all(x.endswith('normal @s') and m.LEAVES in x and m.HELD in x and 'owxb_phase' not in x for x in white))
            self.assertIn('Health:0.0f',node)
            self.assertIn('OnGround:1b',node)
            self.assertIn('attack.timestamp',node)
            self.assertIn('if score #global owxb_age matches 0..1 on attacker',node)

    def test_real_native_event_window_not_the_processing_tick(self):
        for site in m.SITES:
            for t2,t3,grade in ((108,122,3),(107,115,2),(106,112,1)):
                with self.subTest(site=site,grade=grade):
                    a=Commands(self.f,site)
                    a.hit(31,100,1);a.hit(31,t2,1);a.hit(31,t3,1)
                    self.assertEqual(a.outputs,[(31,grade)])
                    self.assertEqual(a.get('@s','owrh_uses3'),9)
                    self.assertEqual(a.get(a.a,'owxb_due'),t3+1+700)
                    self.assertEqual(a.xp,1)
        # Six physical ticks can be only five processing ticks after the
        # previous read; the unchanged courtesy interval is now on hit times.
        a=Commands(self.f,m.SITES[0])
        a.hit(31,100,1);a.hit(31,106,0)
        self.assertEqual(a.get(a.a,'owxb_hits'),2)

    def test_old_event_rejoin_and_failed_delivery_do_not_repeat_rewards(self):
        a=Commands(self.f,'basalt_shoulder')
        a.hit(31,100,2);self.assertEqual(a.get(a.a,'owxb_owner'),0)
        a.hit(31,100,0);a.hit(44,110,0);self.assertEqual(a.get(a.a,'owxb_owner'),31)
        a.leaves[31]+=1;a.hit(31,110,0)
        self.assertEqual((a.get(a.a,'owxb_hits'),a.get(a.a,m.HELD)),(1,1))
        a.hit(31,120,0);a.place=False;a.hit(31,130,0)
        self.assertEqual((a.outputs,a.get('@s','owrh_uses3'),a.xp),([],12,0))
        a.place=True;a.hit(31,131,0);a.hit(31,141,0)
        self.assertEqual((a.outputs,a.get('@s','owrh_uses3'),a.xp),([(31,3)],9,1))

    def test_output_rate_and_economy_members_untouched(self):
        changes={k for k in self.old if self.old[k]!=self.f[k]}
        self.assertEqual(changes,{m.F+'load.mcfunction',m.F+'swing.mcfunction',
          *(m.F+k+'/'+site+'.mcfunction' for site in m.SITES for k in ('node','hit','harvest','release'))})
        self.assertEqual(self.result,m.build(self.raw))
        for n in range(1,4):
            key=m.F+f'deliver/{n}.mcfunction'
            self.assertEqual(self.old[key],self.f[key])
        self.assertEqual(self.old[m.F+'profession/award.mcfunction'],self.f[m.F+'profession/award.mcfunction'])
        with self.assertRaisesRegex(ValueError,'exact V5/V7'):m.build(self.raw+b' ')


if __name__=='__main__':unittest.main()
