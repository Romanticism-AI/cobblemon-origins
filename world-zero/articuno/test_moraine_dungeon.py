from collections import deque
from moraine_dungeon import *

def test_voxel_route_and_bounds():
    block = {(x,y,385): 'air' for x in range(143,148) for y in range(73,77)}
    architecture(lambda x,y,z,m: block.__setitem__((x,y,z),m), lambda x,z: 78)
    x0,x1,y0,y1,z0,z1=BOUNDS
    assert all(x0<=x<=x1 and y0<=y<=y1 and z0<=z<=z1 for x,y,z in block if z!=385)
    q=deque([ENTRY])
    seen={ENTRY}
    while q:
        x,y,z=q.popleft()
        for a,b in [(x+1,z),(x-1,z),(x,z-1),(x,z+1)]:
            for j in (y,y+1,y-1):
                p=(a,j,b)
                if p in seen or block.get(p)!='air' or block.get((a,j+1,b))!='air':
                    continue
                if block.get((a,j-1,b))=='air':
                    continue
                seen.add(p)
                q.append(p)
    assert {INTRO,TEST,BOSS,(152,68,425)} <= seen

def test_encounter():
    r=Run()
    assert r.interact('return',0)=='no-change'
    assert r.interact('exit',0)=='walk-out'
    assert r.interact('gauge',0)=='no-change'
    assert r.interact('drain',0)=='watch-the-waterline'
    assert r.interact('gauge',0)=='frostline-awake'
    assert not r.strike(44,True)
    assert not r.strike(45,False)
    for tick in [45,145,245]:
        assert r.strike(tick,True)
        assert not r.strike(tick+1,True)
        assert r.interact('exit',tick)=='walk-out'
    assert r.rewarded and r.interact('return',250)=='return-to-mouth'
