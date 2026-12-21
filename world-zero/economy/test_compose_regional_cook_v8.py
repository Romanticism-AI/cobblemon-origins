"""Exact 27+2 composition tests; no fixture substitutes for archived bytes."""
import json,os,unittest
from pathlib import Path
import compose_regional_cook_v8 as m
from stormfern_usable_repair_reserve import read

class CookV8(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keys=('BASE','LINKED','PROGRESSION','FINAL')
        if not all(os.getenv('ORIGINS_COOK_V8_'+k) for k in keys):raise unittest.SkipTest('requires four exact archived fixtures')
        cls.args=tuple(Path(os.environ['ORIGINS_COOK_V8_'+k]).read_bytes() for k in keys)
        cls.result,cls.proof=m.build(*cls.args)
        cls.before=read(cls.args[0],m.BASE);cls.after=read(cls.result,m.c.sha(cls.result))

    def test_exact_deterministic_graph(self):
        self.assertEqual(m.c.sha(self.result),'91ee14bcd736d04a3934deafb4a5e44f4461772f1ebb3139c6eb9501d02a7e01')
        self.assertEqual(self.result,m.build(*self.args)[0]);self.assertEqual(len(self.proof['members']),29)
        self.assertEqual(sum(self.before[k]==self.after[k] for k in self.before if k.startswith(m.c.REVIEW)),25)
        self.assertFalse(self.proof['runtimeActivated']);self.assertFalse(self.proof['nativePlayed'])

    def test_actual_nested_peers_and_chalk_only_metadata(self):
        pre=read(self.before[m.c.REVIEW+m.CHALK],m.c.sha(self.before[m.c.REVIEW+m.CHALK]))
        post=read(self.after[m.c.REVIEW+m.CHALK],self.proof['members'][m.CHALK]);self.assertEqual(set(pre),set(post))
        self.assertEqual([k for k in pre if pre[k]!=post[k]],[m.regional.CHALK_INFO])
        info=json.loads(post[m.regional.CHALK_INFO]);self.assertEqual(info['sootcapPeerSha256'],self.proof['members'][m.SOOT])
        for realm,pack,meta in ((2,m.SILT,m.SILT_INFO),(3,m.SOOT,m.regional.SOOT_INFO)):
            p=read(self.after[m.c.REVIEW+pack],self.proof['members'][pack]);d=json.loads(p[meta])
            self.assertEqual(d['sources'],{'workshop':self.proof['members'][m.c.NAMES['workshop']], 'articunoCookCurve':self.proof['members'][m.c.NAMES['cook']]})
            self.assertEqual(json.loads(p[m.PEER])['predecessor'],m.expansion.PINS[realm]);self.assertFalse(d['active'])

    def test_refuse_substitution_before_output(self):
        for i in range(4):
            with self.subTest(i=i):
                args=list(self.args);args[i]+=b'\x00'
                with self.assertRaises(ValueError):m.build(*args)

if __name__=='__main__':unittest.main()
