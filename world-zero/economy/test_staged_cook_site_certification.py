"""Actual sequential certificate command execution in bounded fake loaded facts."""
import os,unittest,json,re
from pathlib import Path
import staged_cook_site_certification as m
from test_regional_cook_linked_commands import Interpreter
from stormfern_usable_repair_reserve import read

class CertificateInterpreter(Interpreter):
    def __init__(self,raw,rows):
        super().__init__(raw);self.rows=rows;self.loaded=set();self.bad=set();self.bad_links=set();self.dimension='minecraft:overworld';self.kills=0
        self.byshape={r['shapeFunction']:k for k,r in rows.items()};self.set('#armed',m.e.G,0)
    def guard(self,p):
        if p.startswith('dimension '):return p[10:]==self.dimension
        if p.startswith('loaded '):return p[7:] in self.loaded
        if p.startswith('function '):
            name=p[9:]
            if name in self.byshape:
                key=self.byshape[name];return set(self.rows[key]['loaded'])<=self.loaded and key not in self.bad
            if name in self.bad_links:return False
        return super().guard(p)
    def execute(self,x):
        if x.startswith('execute in minecraft:overworld positioned ') and ' run kill @e[' in x:
            self.kills+=1;return None
        if x.startswith('execute ') and ' in minecraft:overworld ' in x:
            # Native command temporarily selects overworld; the fixture
            # carries only the exact loaded facts of that dimension.
            old=self.dimension;self.dimension='minecraft:overworld'
            try:return super().execute(x.replace(' in minecraft:overworld ',' ',1))
            finally:self.dimension=old
        return super().execute(x)
    def visit(self,k):self.loaded=set(self.rows[k]['loaded'])
    def cert(self,k):return self.call(m.e.NS+':operator/certify/'+k)
    def arm(self):return self.call(m.e.NS+':operator/arm')
    def lifecycle(self):
        # Execute actual added pre-node lifecycle checks, not fake clock,
        # player, marker spawn or entity interactions.
        lines=self.functions[m.e.NS+':tick'];start=lines.index(f'scoreboard players operation #prior {m.e.NOW} = #clock {m.e.NOW}')+1
        self.assert_expected_lifecycle(lines[start:start+11])
        for line in lines[start:start+11]:
            if self.execute(line) is not None:return
    @staticmethod
    def assert_expected_lifecycle(ls):
        if len(ls)!=11 or not all('run return run function origins_cook_supply_expansion:operator/disarm' in x for x in ls):raise AssertionError('wrong lifecycle command scope')

class Certification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        name=os.getenv('ORIGINS_CERTIFICATION_BASE');new=os.getenv('ORIGINS_CERTIFICATION_REVIEW')
        if not name or not new:raise unittest.SkipTest('exact relocation and certification review required')
        cls.base=Path(name).read_bytes();cls.result,cls.proof=m.build(cls.base);cls.expected=Path(new).read_bytes();cls.rows=cls.proof['certificateShapeRoster']

    def test_exact_candidate_and_original_peers(self):
        self.assertEqual(self.result,self.expected);self.assertEqual(m.e.h(self.result),'d41a9092a4abf7d3d6967cadd1c4fddda9df5bd9a6ed898bf8effbf19babb3ba')
        old=read(self.base,m.BASE);new=read(self.result,m.e.h(self.result));before=m.c.c.c.manifest(old)
        self.assertEqual({k for k in before if old[m.c.c.c.REVIEW+k]!=new[m.c.c.c.REVIEW+k]},{m.MEMBER})
        self.assertFalse(self.proof['runtimeActivated']);self.assertTrue(self.proof['liveHarvestStillShapeGuarded'])

    def test_fail_before_sequential_site_visits_and_old_multi_loaded_gate(self):
        old=CertificateInterpreter(self.base,self.rows);old.visit(m.ORDER[0]);self.assertEqual(old.arm(),0)
        c=CertificateInterpreter(self.result,self.rows);self.assertEqual(c.arm(),0)
        for i,key in enumerate(m.ORDER):
            c.visit(key);self.assertEqual(c.cert(key),1);self.assertEqual(c.get('#cse_'+key,m.CERT),1)
            self.assertEqual(c.arm(),int(i==6))
        self.assertEqual(c.get('#armed',m.e.G),1);self.assertEqual(c.cert(m.ORDER[-1]),0)
        c.loaded=set();c.lifecycle();self.assertEqual(c.get('#armed',m.e.G),1) # no false disarm from unloaded world

    def test_failed_recert_zero_and_wrong_dimension_or_base(self):
        c=CertificateInterpreter(self.result,self.rows);k=m.ORDER[0];c.visit(k);self.assertEqual(c.cert(k),1)
        c.bad.add(k);self.assertEqual(c.cert(k),0);self.assertEqual(c.get('#cse_'+k,m.CERT),0)
        c.bad.clear();c.dimension='minecraft:the_nether';self.assertEqual(c.cert(k),0)
        c.dimension='minecraft:overworld';c.set('#armed',self.rows[k]['gate'],0);self.assertEqual(c.cert(k),0)
        c.set('#armed',self.rows[k]['gate'],1);c.bad_links.add(self.rows[k]['link']);self.assertEqual(c.cert(k),0)

    def test_loaded_contradiction_disarms_all_before_node_tick(self):
        c=CertificateInterpreter(self.result,self.rows)
        for k in m.ORDER:c.visit(k);self.assertEqual(c.cert(k),1)
        self.assertEqual(c.arm(),1);k=m.ORDER[3];c.visit(k);c.bad.add(k)
        c.loaded.remove(self.rows[k]['loaded'][0]);c.lifecycle();self.assertEqual(c.get('#armed',m.e.G),1)
        c.visit(k);c.lifecycle();self.assertEqual(c.get('#armed',m.e.G),0)
        self.assertTrue(all(c.get('#cse_'+k,m.CERT)==0 for k in m.ORDER));self.assertGreater(c.kills,0);self.assertEqual(c.arm(),0)

    def test_base_revocation_and_load_reset(self):
        c=CertificateInterpreter(self.result,self.rows)
        for k in m.ORDER:c.visit(k);self.assertEqual(c.cert(k),1)
        self.assertEqual(c.arm(),1);c.set('#armed',self.rows[m.ORDER[0]]['gate'],0);c.lifecycle();self.assertEqual(c.get('#armed',m.e.G),0)
        self.assertTrue(all(c.get('#cse_'+k,m.CERT)==0 for k in m.ORDER))
        body=c.functions[m.e.NS+':load'];self.assertTrue(all(f'scoreboard players set #cse_{k} {m.CERT} 0' in body for k in m.ORDER))

if __name__=='__main__':unittest.main()
