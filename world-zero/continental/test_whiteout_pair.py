"""Compiler, exact geometry and independent private-election contract tests."""
from dataclasses import dataclass
from math import dist,floor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest

import whiteout_pair as pair

@dataclass
class Reader:
    name:str
    role:int
    until:int=0
    ticket:int=0
    lease:int=0
    answer:int=0
    live:bool=True
    level:int=10
    home:int=1
    at:str='reader'
    done:bool=False


def assemble(players,t,serial):
    candidates=[[p for p in players if p.live and p.at=='reader' and p.home==1 and p.level==10 and
                 not p.ticket and p.until>t and p.role==i] for i in (1,2)]
    if [len(s) for s in candidates]!=[1,1]:
        return False
    for (p,) in candidates:
        p.ticket,p.lease,p.until=serial,t+pair.LEASE,0
    return True


def compare(a,players,t,choice):
    if not (a.ticket and a.lease>t and a.live and a.at=='compare' and not a.done):
        return False
    friends=[p for p in players if p.role!=a.role and p.ticket==a.ticket and p.live and p.lease>t and p.at=='compare']
    if len(friends)!=1:
        return False
    b=friends[0]
    if choice==4:
        a.answer=b.answer=0
        return False
    a.answer=t+pair.WINDOW
    if choice==3 and not b.done and b.answer>t:
        a.done=b.done=True
        a.answer=b.answer=0
        return True
    return False


class WhiteoutPair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files,cls.audit=pair.build(*SOURCES)

    def function(self,key):
        return self.files[f'data/{pair.NS}/function/{key}.mcfunction'].decode()

    def test_exact_ray_targets_and_reciprocal_compare_pads(self):
        pts={}
        for c in json.loads(SOURCES[0].read_text())['chunks']:
            for x,z,lo,hi,mat in c['columns']:
                for y in range(lo,hi+1):
                    pts[(16*c['cx']+x,y,16*c['cz']+z)]=mat
        def first(a,direction):
            return next((v for n in range(1,70)
                         if (v:=tuple(floor(u+.2*n*d) for u,d in zip(a,direction))) in pts),None)
        for i,(seat,target,material) in pair.VIEWS.items():
            x,y,z=seat
            a=(x+.5,y+1.62,z+.5)
            b=tuple(v+.5 for v in target)
            direction=tuple((v-u)/dist(a,b) for u,v in zip(a,b))
            self.assertEqual(first(a,direction),target)
            self.assertNotEqual(first(a,tuple(-d for d in direction)),target)
            self.assertEqual(pts[target],material)
            self.assertIn('positioned ^ ^ ^0.20',self.function(f'ray/{i}'))
        self.assertEqual(self.audit['steps_from_hall'],self.audit['steps_back'])
        self.assertEqual(pair.PADS,{1:(-632,159,-2330),2:(-632,159,-2327)})
        self.assertFalse(self.audit['installed'] or self.audit['binds_canonical_duo_tickets'])

    def test_mutual_intent_expires_and_does_not_cross_pairs(self):
        a,b,x=Reader('A',1,150),Reader('B',2,0),Reader('X',2,150,home=2)
        self.assertFalse(assemble([a,b,x],10,1))
        b.until=12
        self.assertFalse(assemble([a,b,x],12,1))
        b.until=150; b.level=9
        self.assertFalse(assemble([a,b,x],13,1))
        b.level=10;x.home=1
        self.assertFalse(assemble([a,b,x],13,1),'ambiguous seat')
        x.at='outside'
        self.assertTrue(assemble([a,b,x],13,1))
        c,d=Reader('C',1,150),Reader('D',2,150)
        self.assertTrue(assemble([a,b,c,d],14,2))
        for p in [a,b,c,d]:
            p.at='compare'
        self.assertFalse(compare(a,[a,b,c,d],20,3))
        self.assertFalse(compare(d,[a,b,c,d],21,3),'another pair cannot confirm the wall reading')
        self.assertFalse(compare(b,[a,b,c,d],120,3),'first answer expired')
        self.assertFalse(compare(a,[a,b,c,d],121,4),'wrong sequence clears both ready answers')
        self.assertFalse(compare(a,[a,b,c,d],122,3))
        self.assertTrue(compare(b,[a,b,c,d],123,3))
        self.assertFalse(compare(a,[a,b,c,d],124,3),'completion does not replay')
        self.assertFalse(c.done or d.done)
        c.live=False
        self.assertFalse(compare(d,[a,b,c,d],124,3),'disconnect cannot be replaced by a different pair')

    def test_compiled_boundaries_and_authority(self):
        all_mc='\n'.join(v.decode() for k,v in self.files.items() if k.endswith('.mcfunction'))
        for banned in ('ogs_', 'ogp_', 'owf_group','ocs_', 'owzp_xp','setblock ','fill ','give ','summon ','teleport ','forceload ','loot ','experience '):
            self.assertNotIn(banned,all_mc)
        self.assertIn('minecraft.custom:minecraft.leave_game',self.function('load'))
        self.assertIn('operator/disarm',self.function('load'))
        self.assertIn('set #armed owfw_ctl 0',self.function('operator/disarm'))
        self.assertIn('scoreboard players enable @s owfw_in',self.function('player'))
        scope=self.function('hall')
        for guard in ('owz_realm=1','owpa_home=1','owzp_lv=10','gamemode=adventure','owpa_slot1=1','owca_death=0','dimension minecraft:overworld'):
            self.assertIn(guard,scope)
        seek=self.function('pair/seek')
        for guard in ('owfw_offer > #now','owfw_leave = @s owfw_stamp','#n1 owfw_ctl matches 1','#n2 owfw_ctl matches 1'):
            self.assertIn(guard,seek)
        for i in (1,2):
            compiled=self.function(f'compare/{i}')
            for guard in ('owfw_run = #r','owfw_answer > #now','owfw_lease > #now','owfw_leave = @s owfw_stamp',
                          'OnGround:1b','owfw_done=0'):
                self.assertIn(guard,compiled)
        self.assertIn('owca_gate',self.function('operator/arm'))
        self.assertIn('owpa_gate',self.function('operator/arm'))

    def test_deterministic_candidate_and_tampered_source_denied(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            a,b=(root/'a.zip',root/'b.zip')
            pair.export(*SOURCES,a)
            pair.export(*SOURCES,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            fake=root/'fake.json'
            fake.write_bytes(SOURCES[0].read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'unreviewed'):
                pair.build(fake,SOURCES[1])

if __name__=='__main__':
    SOURCES=tuple(map(Path,sys.argv[1:]))
    if len(SOURCES)!=2:
        raise SystemExit('usage: test_whiteout_pair.py SPARSE_JOB PROOF')
    unittest.main(argv=sys.argv[:1],verbosity=2)
