import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moltres'))
import ashford_channel as ash
import quarry_drifts as quarry
import sparse_world as sparse


class QuarryDriftsTest(unittest.TestCase):
    def test_new_segments_preserve_milestone_and_branch_join_heights(self):
        self.assertEqual(quarry.START,ash.END)
        self.assertEqual(quarry.CENTER[-1],quarry.END)
        spine={(x,z):y for x,y,z in ash.interpolate(quarry.CENTER)}
        for x,y,z in (quarry.BENCH[0],quarry.BENCH[-1],quarry.SIGHT[0]):
            self.assertEqual(spine[x,z],y)

    def test_prior_geometry_must_match_all_published_immutable_jobs(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)
            file=path/'ashford_gate.json';file.write_text('{"fake":true}')
            with self.assertRaisesRegex(ValueError,'12 original Ashford jobs'):
                quarry.source_ashford(path,'sha',{})
            self.assertEqual(file.read_text(),'{"fake":true}')

    def test_sparse_band_partition_precise_and_material_preserving(self):
        x,z=-1835,1290
        mask={'moltres':{(x//16,z//16):tuple(1<<x%16 if i==z%16 else 0 for i in range(16))}}
        authored={(x,80,z):'basalt',(x,81,z):'basalt',(x,82,z):'calcite',(x,84,z):'obsidian'}
        result=quarry.partition(authored,'hash',mask)
        self.assertEqual(len(result),1)
        job,chunks,blocks=result[0]
        self.assertEqual((chunks,blocks),(1,4))
        self.assertEqual(job['schema'],sparse.JOB_SCHEMA)
        self.assertEqual(job['chunks'][0]['columns'],[[x%16,z%16,80,81,'basalt'],
                         [x%16,z%16,82,82,'calcite'],[x%16,z%16,84,84,'obsidian']])

if __name__=='__main__':unittest.main()
