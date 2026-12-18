"""Independent offline guard, balance, fixture and authority audit."""
import io
import os
from pathlib import Path
import unittest
from zipfile import ZipFile
from stage_blackglass_latch import NS, PORTS, STOPS, derive

ROOT=os.getenv('ORIGINS_BLACKGLASS_LATCH_EVIDENCE')

class LatchPack(unittest.TestCase):
    def test_signed_control_intent(self):
        self.assertEqual(set(PORTS),{'inspect','slag','tuff','weigh','release'})
        self.assertEqual(STOPS['old_west_contact'],(-1204,102,2076))
        self.assertEqual(STOPS['old_east_contact'],(-1175,101,2072))

    @unittest.skipUnless(ROOT,'exact private 865e and dungeon proof needed')
    def test_exact_fixture_and_forbidden_authority(self):
        root=Path(ROOT)
        a,pack=derive(root/'stage20-865e.zip',root/'dungeons/blackglass/Blackglass-Hoist-L6-Proof.json')
        b,q=derive(root/'stage20-865e.zip',root/'dungeons/blackglass/Blackglass-Hoist-L6-Proof.json')
        self.assertEqual((a,pack),(b,q))
        self.assertEqual([len(a['out'])-1,len(a['back'])-1],[153,128])
        self.assertEqual({tuple(p) for p in a['out']} & {tuple(p) for p in a['back']},{tuple(a['out'][-1])})
        self.assertEqual(len(a['sourceRegions']),42)
        with ZipFile(io.BytesIO(pack)) as z:
            load=z.read(f'data/{NS}/function/load.mcfunction').decode()
            tick=z.read(f'data/{NS}/function/tick.mcfunction').decode()
            self.assertIn('scoreboard players set #armed owhl_gate 0',load)
            self.assertEqual(tick.count('run summon minecraft:interaction'),5)
            for k in PORTS:
                press=z.read(f'data/{NS}/function/press/{k}.mcfunction').decode()
                self.assertIn('owzp_lv=6..10',press)
                self.assertIn('owpa_home=3',press)
                self.assertIn('owz_realm=3',press)
                self.assertIn('distance=..0.62',press)
                self.assertIn('if score #armed ocs_ctl matches 0',press)
                self.assertIn('OnGround:1b',press)
            for n in z.namelist():
                if not n.endswith('.mcfunction'):continue
                text=z.read(n).decode()
                for bad in (' setblock ',' give ', ' loot ', ' experience ', ' damage ', ' tp ', 'spawnpoint ',
                            'cobblemon:', 'scoreboard players set @s owzp_', 'scoreboard players set #armed ocs_ctl'):
                    self.assertNotIn(bad,' '+text,n)
            self.assertIn('matches 4 run return run function '+NS+':accepted',z.read(f'data/{NS}/function/event/weigh.mcfunction').decode())
            self.assertIn('matches 2',z.read(f'data/{NS}/function/event/release.mcfunction').decode())

if __name__=='__main__':
    unittest.main()
