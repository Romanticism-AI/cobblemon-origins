"""Geometry/graph checks independent of the large Anvil generation."""
import unittest
from collections import deque
from lands import (here, DATA, EXTRA, seals, resonators, REGIONAL_LINKS,
                   PLACES, BOSSES)
from dungeons import mine, temple, peak, vault
from architecture import hub
from echo_mine import stair_cells, grade_clear, landmark_ray, clear_ray, CAMERAS, MOUTH, HOIST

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
    def test_echo_mine_approach(self):
        v=Volume()
        a,y,b=here(0,'mine')
        # Synthetic terrace provides natural side terrain; the world exporter
        # repeats these checks against the actual generated volume and surface.
        v.box(a-40,y-2,b-38,a+45,y,b+35,'stone')
        mine(0,v.put,v.box)
        def read(u,h,t):return v.grid.get((a+u,y+h,b+t),'air')
        cells=stair_cells()
        self.assertGreater(len(cells),33)
        self.assertTrue(all(abs(u-U)+abs(t-T)==1 for (u,h,t),(U,H,T) in zip(cells,cells[1:])))
        self.assertFalse(grade_clear(read,lambda u,t:0))
        for u in (8,10,12):
            self.assertTrue(v.floor(a+u,y,b+12))
            self.assertTrue(v.clear(a+u,y,b+12))
        self.assertEqual(read(*HOIST),'stripped_spruce_log')
        v.put(a+34,y+1,b+27,'stone')
        self.assertIn((34,0,27,'clearance'),grade_clear(read,lambda u,t:0))
        v.put(a+34,y+1,b+27,'air')
        u,h,t=CAMERAS[0]
        self.assertTrue(landmark_ray(read,(u+.5,2.62,t+.5),tuple(k+.5 for k in HOIST)))
        for u,h,t in CAMERAS[1:]:
            self.assertTrue(clear_ray(read,(u+.5,2.62,t+.5),tuple(k+.5 for k in MOUTH)))
        self.assertFalse(clear_ray(read,(15.5,4.0,10.5),(7.5,4.0,6.5)))
    def test_hub(self):
        v=Volume();people=[]
        hub(v.put,v.box,lambda *a:people.append(a),lambda *a:None,'Eira')
        self.assertEqual(len(people),1)
        for z in range(-15,17):
            self.assertTrue(v.clear(0,70,z),z)
if __name__=='__main__':unittest.main()
