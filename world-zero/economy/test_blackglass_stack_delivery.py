"""Component and fallback command regressions against exact Blackglass inputs."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import unittest

import blackglass_stack_delivery as m


def simulate(files,grade,inv,fail_postcheck=False):
    """Narrow inventory witness driven by emitted tests, not a native server."""
    out=list(inv)
    root=files[m.P+f'deliver/{grade}.mcfunction'].decode().splitlines()
    for row in root:
        if f'run function {m.NS}:deliver_stack/' in row:
            fn=row.rsplit(':',1)[1]
            helper=files[m.P+fn+'.mcfunction'].decode().splitlines()
            index=int(fn.rsplit('/',1)[1])
            candidate=out[index]
            if not candidate:continue
            c,n=candidate
            span=re.search(r'\bmatches (\d+)\.\.(\d+) run return 0',helper[1])
            if not int(span[1])<=n<=int(span[2]):continue
            exact=re.search(' set value (.*)$',helper[5])[1]
            if c!=exact:continue
            assert f'scoreboard players set @s {m.ATTEMPT} 1' in helper[8]
            assert helper[9].endswith(' '+m.M)
            out[index]=(c,n+1)
            return out,not fail_postcheck
        if 'run item replace entity' in row:
            slot=row.split('run item replace entity @s ',1)[1].split()[0]
            index=dict(m.SLOTS)[slot]
            if out[index] is None:
                out[index]=(m.components(grade),1)
                return out,True
    return out,False


@unittest.skipUnless(os.getenv('ORIGINS_BLACKGLASS_STACK_INPUT'),'exact canonical or Fresh Beats archive required')
class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_BLACKGLASS_STACK_INPUT']).read_bytes()
        cls.old=m.read(cls.raw,sha256(cls.raw).hexdigest())
        result=m.build(cls.raw)
        cls.new=m.read(result,sha256(result).hexdigest())

    def test_old_fails_with_inventory_full_but_exact_63_stack_accepts_one(self):
        for q in (1,2,3):
            for slot in (0,8,9,35):
                full=[('other',64)]*36
                full[slot]=(m.components(q),63)
                self.assertEqual((full,False),simulate(self.old,q,full))
                wanted=list(full);wanted[slot]=(m.components(q),64)
                self.assertEqual((wanted,True),simulate(self.new,q,full))
                self.assertEqual((wanted,False),simulate(self.new,q,wanted))

    def test_wrong_component_or_grade_falls_back_to_original_free_slot(self):
        for supplied in (m.components(2),m.components(1).replace('Copper','Ore'),
                         m.components(1)[:-1]+',"minecraft:max_stack_size":16}'):
            inv=[('other',64)]*36;inv[0]=(supplied,3)
            self.assertEqual((inv,False),simulate(self.new,1,inv))
            inv[9]=None;expected=list(inv);expected[9]=(m.components(1),1)
            self.assertEqual((expected,True),simulate(self.new,1,inv))

    def test_no_alternative_output_after_ambiguous_native_mutation(self):
        inv=[None]*36
        inv[4]=(m.components(1),17)
        inv[5]=(m.components(1),20)
        want=list(inv);want[4]=(m.components(1),18)
        self.assertEqual((want,False),simulate(self.new,1,inv,True))
        for q in (1,2,3):
            source=self.new[m.P+f'deliver/{q}.mcfunction'].decode()
            self.assertLess(source.index(f'if score @s {m.ATTEMPT} matches 1 run return 0'),
                            source.index('run item replace entity'))
            for slot,n in m.SLOTS:
                helper=self.new[m.P+f'deliver_stack/{q}/{n}.mcfunction'].decode()
                self.assertIn(f'Inventory[{{Slot:{n}b}}].components',helper)
                self.assertEqual(helper.count(f'if items entity @s {slot} '),2)
                self.assertIn('run item modify entity @s '+slot,helper)
                self.assertEqual(1,helper.count('run item modify entity'))
                self.assertIn(f'unless score @s {m.AFTER} = @s {m.COUNT}',helper)

    def test_byte_exact_fallback_no_economy_or_timing_overrides(self):
        changed={k for k in self.old if self.old[k]!=self.new[k]}
        self.assertEqual(changed,{m.P+'load.mcfunction'}|{m.P+f'deliver/{q}.mcfunction' for q in (1,2,3)})
        for q in (1,2,3):
            path=m.P+f'deliver/{q}.mcfunction'
            self.assertTrue(self.new[path].endswith(self.old[path]))
        self.assertEqual(json.loads(self.new['data/'+m.NS+'/item_modifier/add_one_blackglass.json']),
                         {'function':'minecraft:set_count','count':1,'add':True})
        with self.assertRaisesRegex(ValueError,'exact canonical'):m.build(self.raw+b' ')


@unittest.skipUnless(os.getenv('ORIGINS_BLACKGLASS_NATIVE_CP'),'exact extracted signed Java dependency classpath required')
class Codec(unittest.TestCase):
    def test_native_serialization_component_comparison_and_exact_slot(self):
        root=Path(__file__).resolve().parent
        out=subprocess.check_output([os.getenv('JAVA','java'),'-Xmx185m','-XX:+UseSerialGC',
              '-XX:ActiveProcessorCount=1','-cp',os.environ['ORIGINS_BLACKGLASS_NATIVE_CP'],
              str(root/'native/BlackglassStackCodecAudit.java'),
              '{"function":"minecraft:set_count","count":1,"add":true}'],text=True,timeout=30)
        self.assertEqual([f'{q}\t{m.components(q)}' for q in (1,2,3)],
                         [ln.split('[STDOUT]: ',1)[-1] for ln in out.splitlines() if '\t' in ln])


if __name__=='__main__':unittest.main()
