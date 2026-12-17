from collections import deque
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from fulgar_runworks import ENTRY,architecture,CurrentPath,BANKS
from build_fulgar_pack import build

def test_geometry():
    v={(108,y,z):'air' for y in range(84,88) for z in range(548,553)}
    p=architecture(lambda x,y,z,m:v.__setitem__((x,y,z),m),lambda x,z:93)
    assert all(63<=x<=108 and 78<=y<=93 and 529<=z<=571 for x,y,z in v)
    def walk(s):
        q=deque([s]);seen={s}
        while q:
            x,y,z=q.popleft()
            for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                for h in (y,y+1,y-1):
                    k=(a,h,b)
                    if (k not in seen and v.get(k)=='air' and v.get((a,h+1,b))=='air'
                        and v.get((a,h-1,b)) not in ('air','water','lava','magma_block')):
                        seen.add(k);q.append(k)
        return seen
    reached=walk(ENTRY)
    assert (107,84,550) in reached
    for loc in [*p['banks'].values(),p['verify']]:
        assert loc in reached and ENTRY in walk(loc),loc
    assert 'water' not in v.values() and 'lava' not in v.values()
    print(len(reached),'dry interior cells')

def test_trial():
    a,b=CurrentPath(),CurrentPath()
    assert not a.choose('earth') and not b.verify()
    for _,correct,bank in BANKS:
        wrong=next(n for n,*_ in bank if n!=correct)
        assert not a.choose(wrong) and a.choose(correct)
    assert a.verify() and a.exit()=='walk-out'
    assert not b.verify() and b.stage==0
    with TemporaryDirectory() as d:
        p=Path(d);build(p,ENTRY)
        assert all(json.loads((p/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]} for n in ('load','tick'))
        assert len(list((p/'data/origins_fulgar/advancement').glob('*.json')))==7

if __name__=='__main__':
    test_geometry()
    test_trial()
    print('Fulgar exact threshold, every control round-trip, isolated stage and dormant hooks PASS')
