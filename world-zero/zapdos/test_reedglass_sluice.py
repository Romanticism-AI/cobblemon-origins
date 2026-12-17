from collections import deque
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from reedglass_sluice import architecture,Diversion,ENTRY,FACE
from build_reedglass_pack import build,ORDER

def test_routes():
    steps={(215,y,z):'air' for y in range(73,77) for z in range(363,368)}
    p=architecture(lambda x,y,z,m:steps.__setitem__((x,y,z),m),lambda x,z:80)
    def walk(start):
        q=deque([start]);seen={start}
        while q:
            x,y,z=q.popleft()
            for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                for h in (y,y+1,y-1):
                    k=(a,h,b)
                    if (k not in seen and steps.get(k)=='air' and steps.get((a,h+1,b))=='air'
                        and steps.get((a,h-1,b)) not in ('air','water')):
                        seen.add(k);q.append(k)
        return seen
    from_door=walk(ENTRY)
    for name,point in p['anchors'].items():
        assert point in from_door and ENTRY in walk(point),name
    assert all(168<=x<=215 and 63<=y<=79 and 344<=z<=386 for x,y,z in steps)
    assert sum(v=='water' for v in steps.values())>=100

def test_independent_replays_and_inactive_pack():
    a,b=Diversion(),Diversion()
    assert a.event('outlet')=='walk-out' and a.event('relief')=='no-change'
    for n in ORDER:result=a.event(n)
    assert result=='complete' and a.event('outlet')=='walk-out'
    assert b.stage==0 and b.event('tailrace')=='no-change'
    with TemporaryDirectory() as folder:
        build(Path(folder),ENTRY,FACE)
        for name in ('tick','load'):
            p=Path(folder)/f'data/minecraft/tags/function/{name}.json'
            assert json.loads(p.read_text())=={'values':[]}

if __name__=='__main__':
    test_routes()
    test_independent_replays_and_inactive_pack()
    print('Reedglass exact dry routes, two independent replays and inert hooks PASS')
