"""Geometry/graph checks independent of the large Anvil generation."""
import unittest
from collections import deque
from lands import (here, DATA, EXTRA, seals, resonators, REGIONAL_LINKS,
                   PLACES, BOSSES)
from dungeons import mine, temple, peak, vault
from architecture import hub

class Volume:
    def __init__(self):self.grid={}
    def put(self,x,y,z,m):self.grid[x,y,z]=m
    def box(self,x,y,z,X,Y,Z,m):
        for a in range(x,X+1):
            for b in range(y,Y+1):
                for c in range(z,Z+1):self.put(a,b,c,m)
    def free(self,x,y,z):return self.grid.get((x,y,z),'air')=='air'
    def floor(self,x,y,z):return not self.free(x,y,z)
    def clear(self,x,y,z):return all(self.free(x,y+i,z) for i in (1,2))

class WorldDesign(unittest.TestCase):
    def test_region_graph(self):
        for r,links in enumerate(REGIONAL_LINKS):
            graph={k:set() for k in PLACES if k!='deep'}
            for line in links:
                for a,b in zip(line.split(),line.split()[1:]):
                    graph[a].add(b);graph[b].add(a)
            seen={'trail'};q=deque(seen)
            while q:
                for k in graph[q.popleft()]-seen:
                    seen.add(k);q.append(k)
            self.assertEqual(seen,set(graph),r)
            pts=[here(r,k) for k in BOSSES]
            for a,b in zip(pts,pts[1:]):
                self.assertGreater((a[0]-b[0])**2+(a[2]-b[2])**2,350**2)
    def test_encounters(self):
        for r in range(3):
            for j,build in enumerate((mine,temple,peak)):
                v=Volume();build(r,v.put,v.box)
                a,y,b=here(r,BOSSES[j])
                self.assertTrue(v.clear(a,y,b),(r,j))
                self.assertTrue(v.floor(a,y,b),(r,j))
                if j:
                    for x,h,z in resonators(r,j):
                        self.assertTrue(v.clear(x,h,z),(r,j,x,h,z))
    def test_vaults(self):
        for d in EXTRA:
            if d['extra']!='vault':continue
            v=Volume();floor=vault(d,v.put,v.box)
            a,y,b=d['pos'];y-=12
            start=(0,4)
            seen={start};q=deque([start])
            while q:
                x,z=q.popleft()
                for u,w in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                    if (u,w) not in floor or (u,w) in seen:continue
                    if not v.clear(a+u,y,b+w):continue
                    seen.add((u,w));q.append((u,w))
            for x,h,z in seals(d):
                self.assertIn((x-a,z-b),seen,d['site'])
    def test_hub(self):
        v=Volume();people=[]
        hub(v.put,v.box,lambda *a:people.append(a),lambda *a:None,'Eira')
        self.assertEqual(len(people),1)
        for z in range(-15,17):
            self.assertTrue(v.clear(0,70,z),z)
if __name__=='__main__':unittest.main()
