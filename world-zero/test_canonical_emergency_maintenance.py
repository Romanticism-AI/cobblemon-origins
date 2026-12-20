"""Execute the emitted transition commands against isolated scoreboard snapshots."""
import os,re,unittest
from pathlib import Path
from canonical_emergency_maintenance import *
from starter_work_orders import SCOPE

class Machine:
    def __init__(self,funcs,realm):
        self.f=funcs;self.realm=realm;self.r=SCOPE[realm][0];self.wear=SCOPE[realm][-2]
        self.s={STAGE:0,REALM:0,ELAPSED:0,DREAD:0,LREAD:0,self.wear:0,'owpa_home':self.r,'owz_realm':self.r}
        self.foot=0;self.eligible=True;self.tool=True;self.issued=True
    def cond(self,line):
        if line.startswith('function '):
            name=line.split(':',1)[1]
            if name=='profile':return self.eligible
            if name.startswith('foot/'):return self.foot==int(name[-1])
            return self.run(name)==1
        if line.startswith('entity @s[tag='):return self.issued
        if line.startswith('items entity @s weapon.mainhand '):return self.tool
        score=re.fullmatch(r'score @s (\w+) matches (-?\d*)(?:\.\.(-?\d*))?',line)
        if score:
            k,lo,hi=score.groups()
            if k not in self.s:return False
            v=self.s[k]
            return v==int(lo) if hi is None else (not lo or v>=int(lo)) and (not hi or v<=int(hi))
        eq=re.fullmatch(r'score @s (\w+) = @s (\w+)',line)
        if eq:return all(k in self.s for k in eq.groups()) and self.s[eq[1]]==self.s[eq[2]]
        raise AssertionError('unmodeled condition '+line)
    def run(self,name):
        for line in self.f[name].splitlines():
            guard=re.fullmatch('execute unless (.+) run return 0',line)
            if guard:
                if not self.cond(guard[1]):return 0
                continue
            if line.startswith('tellraw '):continue
            m=re.fullmatch(r'scoreboard players set @s (\w+) (-?\d+)',line)
            if m:self.s[m[1]]=int(m[2]);continue
            m=re.fullmatch(r'scoreboard players operation @s (\w+) = @s (\w+)',line)
            if m:self.s[m[1]]=self.s[m[2]];continue
            if line=='return 1':return 1
            if line=='return 0':return 0
            raise AssertionError('unmodeled command '+line)
        return 1


class Maintenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(os.environ['ORIGINS_EVIDENCE_ROOT']) if os.environ.get('ORIGINS_EVIDENCE_ROOT') else None
        if cls.root:
            cls.sites=bind(cls.root);cls.f=build(cls.sites)
    def need(self):
        if not self.root:self.skipTest('Exact authored inputs required')
    def test_unbound_default_off(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertIn(f'#armed {GATE} 0',f['load'])
    def test_balanced_lengths_and_nature_of_award(self):
        self.need()
        lengths=[sum(p['dry_graph_steps']) for p in self.sites.values()]
        self.assertEqual(lengths,[374,464,490])
        self.assertLess(max(lengths)/min(lengths),1.32)
        self.assertIn('Upper Freight Bend',self.f['menu/zapdos'])
        all_text='\n'.join(self.f.values())
        self.assertNotRegex('\n'.join(row for row in all_text.splitlines() if not row.startswith('tellraw ')),r'\b(?:give|clear @s minecraft:|item replace|experience|xp add|setblock|teleport)\b')
        self.assertNotRegex(all_text,r'scoreboard players (?:set|add|remove) @s (?:owzp|owrp)\w+')
        for r in self.sites:
            self.assertIn(f'{SCOPE[r][-2]} matches 0..2',self.f['low/'+r])
            self.assertIn('custom_model_data='+str(MODELS[SCOPE[r][0]]),self.f['held/'+r])
            for i in range(3):
                proof=self.f[f'foot/{r}/{i}']
                self.assertIn('OnGround:1b',proof);self.assertEqual(proof.count('minecraft:air'),2)
    def test_real_emitted_transitions_and_no_second_award(self):
        self.need()
        for r,site in self.sites.items():
            m=Machine(self.f,r);st=site['dry_graph_steps']
            m.run('start/'+r);self.assertEqual(m.s[STAGE],1)
            self.assertEqual(m.run('finish/'+r),0)
            for i,step in enumerate(st[:2],1):
                m.foot=i;m.s[ELAPSED]=3*step-1
                self.assertEqual(m.run(f'leg{i}/{r}'),0)
                m.s[ELAPSED]+=1;m.run(f'leg{i}/{r}')
                self.assertEqual(m.s[STAGE],i+1)
            m.foot=0;m.s[ELAPSED]=3*st[2]-1
            self.assertEqual(m.run('finish/'+r),0);self.assertEqual(m.s[m.wear],0)
            m.s[ELAPSED]+=1;m.run('finish/'+r)
            self.assertEqual(m.s[m.wear],3);self.assertEqual(m.s[STAGE],0)
            self.assertEqual(m.run('finish/'+r),0)
            self.assertEqual(m.run('start/'+r),0)
    def test_route_refuses_death_logout_realm_changes_and_wrong_tool(self):
        self.need()
        for r,site in self.sites.items():
            for bad,new in ((DREAD,1),(LREAD,1),('owz_realm',99),('owpa_home',99),(REALM,99)):
                m=Machine(self.f,r);m.run('start/'+r);m.foot=1;m.s[ELAPSED]=3*site['dry_graph_steps'][0]
                m.s[bad]=new
                self.assertEqual(m.run('leg1/'+r),0);self.assertEqual(m.s[m.wear],0)
            m=Machine(self.f,r);m.tool=False
            self.assertEqual(m.run('start/'+r),0)
            m.tool=True;m.issued=False
            self.assertEqual(m.run('start/'+r),0)
    def test_native_stats_read_only_and_load_disarm_clear_state(self):
        self.need()
        code='\n'.join(self.f.values())
        for stat in (DEATH,LEAVE):
            self.assertNotRegex(code,fr'players (?:add|set|reset|remove) @s {stat}\b')
        self.assertIn(f'reset * {STAGE}',self.f['load'])
        self.assertIn(f'reset * {STAGE}',self.f['operator/disarm'])
        for r in self.sites:
            loop=self.f['player/'+r]
            self.assertLess(loop.index(':active/'+r),loop.index(':finish/'+r))
            self.assertLess(loop.index(f'= @s {DEATH}'),loop.index(':active/'+r))

if __name__=='__main__':unittest.main()
