import sys
from pathlib import Path
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import blackglass_copper_hosts as b


class CopperProofTest(unittest.TestCase):
    def test_off_route_host_leaves_both_area_doors_walkable(self):
        ground={(x,49,z):'minecraft:basalt' for x in range(10) for z in range(10)}
        test=[('rock',(4,50,6),(4,50,5),'minecraft:basalt')]
        nodes,dist=b.evaluate(ground,{(4,5)},test,(0,50,5),(9,50,5))
        self.assertEqual(dist,(9,9))
        self.assertFalse(nodes[0]['existing_copper_in_source'])
        with self.assertRaisesRegex(ValueError,'missing'):
            b.evaluate(ground|{(4,50,6):'minecraft:stone'},set(),test,(0,50,5),(9,50,5))
        with self.assertRaisesRegex(ValueError,'off the route'):
            b.evaluate(ground,{(4,6)},test,(0,50,5),(9,50,5))

    def test_all_pack_paths_are_manual_and_placement_is_keep_only(self):
        nodes=[{'id':'rock','host':(4,50,6),'host_base':'minecraft:basalt',
                'standing_feet':(4,50,5),'standing_floor':'minecraft:tuff'}]
        f=b.commands(nodes);values=''.join(f.values())
        self.assertEqual(len(f),3)
        self.assertNotIn('tags/function',str(list(f)))
        self.assertNotIn('give ',values)
        self.assertNotIn('summon ',values)
        self.assertNotIn('schedule ',values)
        self.assertNotIn('scoreboard players set', values)
        install=next(v for k,v in f.items() if k.endswith('/install.mcfunction'))
        self.assertLess(install.index('if entity @a'),install.index('setblock'))
        self.assertLess(install.index('unless loaded'),install.index('setblock'))
        self.assertLess(install.index('if block 4 50 6 minecraft:copper_ore'),install.index('unless block 4 50 6 minecraft:air'))
        self.assertEqual(install.count('setblock'),1)
        self.assertIn('setblock 4 50 6 minecraft:copper_ore keep',install)
        verify=next(v for k,v in f.items() if k.endswith('/verify.mcfunction'))
        self.assertNotIn('setblock',verify)

    def test_material_and_tool_match_approved_profile_without_import(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'source.py'
            file.write_text('raise RuntimeError("never executed")\nPROFILES={"moltres":'+repr(b.PROFILE)+'}')
            self.assertEqual(len(b.read_profile(file)),64)
            file.write_text(file.read_text().replace('423233','999'))
            with self.assertRaisesRegex(ValueError,'differs: cmd'):b.read_profile(file)

if __name__=='__main__':unittest.main()
