"""Independent randomized equivalence against the retained route proof."""
from array import array
from random import Random
from unittest import TestCase,main
from compact_realm_access_routes import CompactGraph,EMPTY,OFF
from chunked_realm_route_graph import ChunkedGraph,address,feet

def pair(old,height):
    a=CompactGraph.__new__(CompactGraph);b=ChunkedGraph.__new__(ChunkedGraph)
    a.old=old;a.oldfeet={p:feet(m) for p,m in old.items()};a.new={}
    b.complex={};b.surface={}
    for (x,z),m in old.items():
        ck,i=address(x,z);b.complex.setdefault(ck,[0]*256)[i]=m
    for (x,z),y in height.items():
        ck,i=address(x,z)
        a.new.setdefault(ck,array('h',[EMPTY])*256)[i]=y
        b.surface.setdefault(ck,array('h',[EMPTY])*256)[i]=y
    return a,b

class Equivalence(TestCase):
    def test_negative_chunk_and_vertical_control(self):
        old={(-17,-1):1<<(64+OFF),(-16,-1):1<<(65+OFF),
             (-16,0):(1<<(64+OFF))|(1<<(68+OFF)),(-15,0):1<<(64+OFF)}
        a,b=pair(old,{(-14,0):65,(-13,0):65,(-12,0):66})
        targets={(-17,65,-1),(-16,66,-1),(-16,65,0),(-12,66,0)}
        self.assertEqual(a.distances((-17,65,-1),targets),b.distances((-17,65,-1),targets))
        for g in a,b:
            with self.assertRaises(ValueError):g.distances((-17,60,-1),targets)
            with self.assertRaises(ValueError):g.distances((-17,65,-1),{(-16,69,0)})
    def test_random_terrain_and_blocked_paths(self):
        for seed in range(30):
            rng=Random(seed);old={};new={}
            for x in range(-19,19):
              for z in range(-3,4):
                h=64+rng.randrange(3)
                if z==0:h=64
                if rng.random()<.4 or x==-19:
                    m=1<<(h+OFF)
                    if z and rng.random()<.3:m|=1<<(h+4+OFF)
                    old[(x,z)]=m
                else:new[(x,z)]=h+1
            a,b=pair(old,new)
            start=(-19,65,0)
            targets={(x,65,0) for x in range(-19,19)}
            self.assertEqual(a.distances(start,targets),b.distances(start,targets))
            for g in a,b:
                with self.assertRaises(ValueError):g.distances(start,{(99,99,99)})
if __name__=='__main__':main()
