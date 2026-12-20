from array import array
import unittest
from compact_realm_access_routes import CompactGraph,EMPTY
from compare_landscape_routes import distances,feet_masks,OFF

class CompactRoutes(unittest.TestCase):
    def test_old_and_new_graded_mixed_exact(self):
        # A short new ridge bridges two original multilevel columns. Compare
        # all exact route lengths, including a downward transition.
        old={(0,0):1<<(1+OFF),(4,0):1<<(2+OFF),(5,0):1<<(1+OFF),(0,1):(1<<(1+OFF))|(1<<(4+OFF))}
        new={(1,0):2,(2,0):3,(3,0):3}
        g=CompactGraph.__new__(CompactGraph);g.old=old;g.oldfeet=feet_masks(old);g.new={}
        for (x,z),h in new.items():
            ck=x//16,z//16
            g.new.setdefault(ck,array('h',[EMPTY])*256)[x%16+16*(z%16)]=h
        full=old|{p:1<<(h-1+OFF) for p,h in new.items()}
        targets={(1,2,0),(2,3,0),(4,3,0),(5,2,0)}
        expect,_=distances(full,feet_masks(full),(0,2,0),targets)
        self.assertEqual(g.distances((0,2,0),targets),expect)
        expect,_=distances(full,feet_masks(full),(5,2,0),{(0,2,0)})
        self.assertEqual(g.distances((5,2,0),{(0,2,0)}),expect)
    def test_source_ceiling_cannot_step_up(self):
        old={(0,0):(1<<(1+OFF))|(1<<(4+OFF))}
        g=CompactGraph.__new__(CompactGraph);g.old=old;g.oldfeet=feet_masks(old);g.new={(0,0): array('h',[EMPTY])*256}
        g.new[(0,0)][1]=3
        with self.assertRaises(ValueError):g.distances((0,2,0),{(1,3,0)})

if __name__=='__main__':unittest.main()
