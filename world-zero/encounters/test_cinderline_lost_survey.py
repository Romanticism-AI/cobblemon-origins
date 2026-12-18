"""Exact geometry plus compiler and independent survey transition checks."""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

import cinderline_lost_survey as survey
ARGS=None

@dataclass
class Journal:
    gauge:bool=False
    trace:bool=False
    trail:int=0
    done:bool=False
    def read(self,name,hit):
        if hit and not self.done:setattr(self,name,True)
    def pass_point(self,k):
        if not (self.gauge and self.trace) or self.done:return
        if k=='low':self.trail=0
        elif k==self.trail:self.trail+=1
        elif k=='old_road' and self.trail==3:self.done=True

class TestSurvey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if ARGS is not None:
            cls.members,cls.audit=survey.compile_pack(*ARGS)
    def require_geometry(self):
        if ARGS is None:
            self.skipTest('run this test file directly with the pinned JOB and PROOF')
    def function(self,n):
        return self.members[f'data/{survey.NS}/function/{n}.mcfunction'].decode()
    def test_exact_distinct_heights_and_open_routes(self):
        self.require_geometry()
        self.assertEqual([x[0][1] for x in self.audit['reads'].values()],[96,97])
        self.assertEqual([x[0][1] for x in self.audit['high_return_witnesses']],[98,99,99])
        self.assertEqual(self.audit['old_road_join'],(-1789,99,1269))
        self.assertTrue(all(v>0 for v in self.audit['independent_dry_mouth_distances'].values()))
        self.assertFalse(self.audit['geometry_writes'] or self.audit['earns_dungeon_clear'])
    def test_per_player_unordered_read_recovery_and_actual_high_route(self):
        a,b=Journal(),Journal()
        a.read('trace',True);a.read('gauge',False)
        a.pass_point(0);self.assertEqual(a.trail,0)
        a.read('gauge',True);a.pass_point('old_road');self.assertFalse(a.done)
        a.pass_point(0);a.pass_point('low')
        self.assertEqual(a.trail,0);self.assertTrue(a.trace and a.gauge)
        for k in (0,1,2,'old_road'):a.pass_point(k)
        self.assertTrue(a.done);self.assertFalse(b.done or b.trace or b.gauge)
        a.pass_point('low');self.assertTrue(a.done)
    def test_fail_closed_no_reward_or_geometry_mutations(self):
        self.require_geometry()
        compiled='\n'.join(x.decode() for k,x in self.members.items() if k.endswith('.mcfunction'))
        for banned in ('summon ','setblock ','fill ','give ','teleport ','forceload ','owzp_xp','ocs_','ogp_','loot ','damage '):
            self.assertNotIn(banned,compiled)
        self.assertIn('operator/disarm',self.function('load'))
        self.assertIn('owcr_ctl 0',self.function('operator/disarm'))
        for term in ('owca_gate','owpa_gate','owzp_lv=3..10','owzp_class=1..5','owpa_home=3','owz_realm=3',
                     'gamemode=adventure','owca_death=0','minecraft:overworld'):
            self.assertIn(term,self.function('tick'))
        self.assertIn('owcr_gauge matches 1 if score @s owcr_trace matches 1',self.function('player'))
        for n in ('gauge','trace'):
            self.assertIn('anchored eyes',self.function('read/'+n))
            self.assertIn('if predicate',self.function('ray/'+n))
            self.assertIn('unless block ~ ~ ~ minecraft:air',self.function('ray/'+n))
        self.assertIn('Neither reading is lost',self.function('route/low'))
        self.assertIn('owcr_trail matches 3',self.function('route'))
        self.assertIn('minecraft:basalt',self.function('route/finish'))
    def test_exact_source_tamper_and_deterministic_build(self):
        self.require_geometry()
        with TemporaryDirectory() as d:
            root=Path(d); a,b=root/'a.zip',root/'b.zip'
            survey.export(*ARGS,a);survey.export(*ARGS,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            modified=root/'modified.json'
            modified.write_bytes(ARGS[0].read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'Unreviewed'):
                survey.verify(modified,ARGS[1])

if __name__=='__main__':
    ARGS=tuple(map(Path,sys.argv[1:]))
    if len(ARGS)!=2:raise SystemExit('usage: test_cinderline_lost_survey.py JOB PROOF')
    unittest.main(argv=sys.argv[:1],verbosity=2)
