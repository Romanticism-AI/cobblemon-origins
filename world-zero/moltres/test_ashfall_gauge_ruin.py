from pathlib import Path
from tempfile import TemporaryDirectory
import os,unittest
from ashfall_gauge_ruin import build,design,X,Y,Z


class GaugeRuin(unittest.TestCase):
    def fixture(self):
        return {(x,95,z):'tuff' for x in range(X-14,X+15) for z in range(Z-10,Z+11)}
    def test_hand_authored_openings_and_structural_connections(self):
        old=self.fixture();blocks,columns=design(old)
        self.assertFalse(old.keys()&blocks.keys())
        for z in (Z-6,Z+6):
            for h in (1,2,3,4):
                self.assertTrue(all((X+x,Y+h,z) not in blocks for x in range(-2,3)))
            self.assertIn((X+3,Y+3,z),blocks)
            self.assertIn((X,Y+7,z),blocks)
        self.assertEqual(blocks[X+7,Y+5,Z],'copper_block')
        self.assertIn((X+5,Y+4,Z),blocks)
        self.assertIn((X+9,Y+4,Z),blocks)
        self.assertTrue(all((X,Y,z) in blocks for z in range(Z-9,Z+10)))
        self.assertIn((X,Z),columns)
    def test_reject_unverified_terrain(self):
        old=self.fixture();old[X,Y+1,Z]='tuff'
        with self.assertRaises(ValueError):design(old)
    @unittest.skipUnless(os.getenv('ORIGINS_SCORIA_MATERIAL_V2') and os.getenv('ORIGINS_CURRENT_GEOMETRY'),'exact native geometry needed')
    def test_exact_real_architecture_output(self):
        with TemporaryDirectory() as td:
            d=build(Path(os.environ['ORIGINS_SCORIA_MATERIAL_V2']),Path(os.environ['ORIGINS_CURRENT_GEOMETRY']),Path(td)/'ruin.zip')
            self.assertEqual(d['archive'],'ffdc05fe568df31dcb3193983b1cd26d583d404682630d51fbd92820a0af456d')
            self.assertEqual((d['addedVoxels'],d['basin_to_entry_steps'],d['entry_to_exit_steps'],d['entry_to_hall_steps']),(1157,36,12,6))
            self.assertEqual(d['oldBlocksChanged'],0)
            self.assertFalse(d['activation'] or d['visualApproval'])

if __name__=='__main__':unittest.main()
