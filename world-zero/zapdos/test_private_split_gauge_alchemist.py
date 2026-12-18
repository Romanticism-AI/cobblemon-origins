from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from zipfile import ZipFile
import unittest
from private_split_gauge_alchemist import build,zip_bytes,NS,BASE

class SplitGauge(unittest.TestCase):
    def test_changed_world_geometry_and_proof_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'exact previously played'):
            build(b'a',b'b',b'c')
    @unittest.skipUnless('GAUGE_NATIVE_BASE' in os.environ,'pinned native-proven geometry inputs required')
    def test_exact_independent_authority_and_no_free_result(self):
        source=tuple(Path(os.environ[k]).read_bytes() for k in ('GAUGE_NATIVE_BASE','GAUGE_NATIVE_OVERLAY','GAUGE_NATIVE_TREAD'))
        world,overlay,tread=source
        self.assertEqual(sha256(world).hexdigest(),BASE)
        f=build(*source)
        self.assertEqual(zip_bytes(*source),zip_bytes(*source))
        for i in range(3):
            changed=list(source); changed[i]+=b'x'
            with self.assertRaisesRegex(ValueError,'exact previously played'):
                build(*changed)
        def s(n):return f[f'data/{NS}/function/{n}.mcfunction']
        self.assertIn('set #armed owra_gate 0',s('load'))
        self.assertIn('owxw_r2=4',s('scope'))
        self.assertIn('owrp_2_alch=1..',s('scope'))
        self.assertIn('polished_andesite',s('terrain'))
        self.assertIn('owra_wrap matches 1..',s('reserve'))
        self.assertIn('owra_fiber matches 2..',s('reserve'))
        for line in s('reserve').splitlines():
            if 'clear @s' in line: self.assertTrue(line.endswith(' 0'))
        self.assertNotIn(f'data/{NS}/function/exchange/1.mcfunction',f)
        with ZipFile(BytesIO(world)) as a:
            w=a.read('ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip')
        with ZipFile(BytesIO(w)) as a:
            self.assertIn('data/origins_professions/item_modifier/consume_one.json',a.namelist())
        for q,time in [(2,12),(3,16)]:
            line=s('exchange/'+str(q))
            self.assertIn('quality:'+str(q),line)
            self.assertIn(f'effect give @s minecraft:slow_falling {time} 0 true',line)
            self.assertLess(line.index('owra_due > #clock'),line.index('effect give'))
            self.assertLess(line.index('active_effects'),line.index('effect give'))
            self.assertLess(line.index(':reserve'),line.index('effect give'))
            self.assertLess(line.index('owra_ok matches 1'),line.index('run item modify'))
            self.assertLess(line.index('owra_paid matches 1'),line.index('owra_due 800'))
        ff='\n'.join(v for k,v in f.items() if k.endswith('.mcfunction'))
        for absent in ('effect give @s minecraft:speed','heal','damage @','scoreboard players add @s owrp','summon','setblock','give @s minecraft:paper'):
            self.assertNotIn(absent,ff)
