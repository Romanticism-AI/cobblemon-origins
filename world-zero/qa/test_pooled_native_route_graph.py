"""Match previous multilevel/compact exact traversal rules."""
from array import array
from collections import defaultdict
import random
import unittest

from compare_landscape_routes import OFF, distances, feet_masks
from pooled_native_route_graph import PooledNativeRouteGraph

def graph(terrain):
    g=PooledNativeRouteGraph.__new__(PooledNativeRouteGraph)
    g.masks=[0];g.feet=[0];g.chunks=defaultdict(lambda:array('I',[0])*256)
    source={}
    for (x,z),heights in terrain.items():
        mask=sum(1<<(y+OFF) for y in heights)
        source[x,z]=mask;g.masks.append(mask);g.feet.append((mask<<1)&~mask&~(mask>>1))
        g.chunks[x//16,z//16][x%16+16*(z%16)]=len(g.masks)-1
    return source,g

class RouteComparison(unittest.TestCase):
    def test_climb_multilevel_under_canopy_across_chunk_seam(self):
        land={(x,z):(80,max(81,82+int(x>0))) for x in range(-4,3) for z in range(-1,2)}
        land[-1,0]=(80,);land[0,0]=(80,);land[0,1]=(80,81);land[0,2]=(81,);land[0,3]=(82,)
        a,g=graph(land)
        start=(-3,83,0);targets={(0,83,3),(2,84,0),(-4,83,0)}
        self.assertEqual(g.distances(start,targets),distances(a,feet_masks(a),start,targets)[0])

    def test_climb_rejection_below_overhang(self):
        a,g=graph({(-1,0):(80,83),(0,0):(81,)})
        with self.assertRaisesRegex(ValueError,'unreachable'):
            g.distances((-1,81,0),{(0,82,0)})

    def test_explicit_partial_measurement_does_not_weaken_default(self):
        _,g=graph({(0,0):(80,),(1,0):(80,),(8,0):(80,)})
        targets={(1,81,0),(8,81,0)}
        with self.assertRaisesRegex(ValueError,'unreachable'):g.distances((0,81,0),targets)
        self.assertEqual(g.distances((0,81,0),targets,allow_missing=True),{(1,81,0):1})
        with self.assertRaisesRegex(ValueError,'unreachable'):g.distances((0,81,0),targets)

    def test_generated_fixtures_match_reference_distances_and_unreachable(self):
        rand=random.Random(5711)
        count=0
        for _ in range(20):
            terrain={(x,z):tuple({rand.randrange(79,82),rand.randrange(81,84)}
                                  |({rand.randrange(85,88)} if rand.random()<.20 else set()))
                     for x in range(-4,6) for z in range(-3,4) if rand.random()>.14}
            a,g=graph(terrain);f=feet_masks(a)
            stances=[(x,y,z) for (x,z),m in f.items() for y in range(80,91) if m&(1<<(y+OFF))]
            for _ in range(25):
                start,target=rand.sample(stances,2)
                try: expected=distances(a,f,start,{target})[0]
                except ValueError:
                    with self.assertRaisesRegex(ValueError,'unreachable'):g.distances(start,{target})
                else:self.assertEqual(g.distances(start,{target}),expected)
                count+=1
        self.assertEqual(count,500)

if __name__=='__main__':unittest.main()
