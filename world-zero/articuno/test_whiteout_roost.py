from collections import deque
from pathlib import Path
from tempfile import TemporaryDirectory
from whiteout_roost import ENTRY,architecture,Trial
from build_whiteout_pack import build

def test_party():
    r=Trial()
    assert r.join('a','holder') and not r.join('a','carrier')
    assert not r.act('a',0,True)
    assert r.join('b','carrier')
    assert not r.act('outsider',0,True) and not r.act('b',0,False)
    assert r.act('b',0,True)
    assert r.leave('a')=='walk-out' and not r.act('b',1,True)
    assert r.join('a','holder')
    for act in range(5):assert r.act('b',act,True)
    assert r.cleared=={'a','b'} and not r.act('outsider',4,True)

def test_blocks():
    voxel={(95,y,z):'air' for y in range(122,126) for z in range(742,747)}
    p=architecture(lambda x,y,z,m:voxel.__setitem__((x,y,z),m),lambda x,z:132)
    assert all(50<=x<=95 and 118<=y<=132 and 723<=z<=765 for x,y,z in voxel)
    def reach(start):
        q=deque([start]);seen={start}
        while q:
            x,y,z=q.popleft()
            for a,b in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
                for h in (y,y+1,y-1):
                    k=(a,h,b)
                    if k in seen or voxel.get(k)!='air' or voxel.get((a,h+1,b))!='air' or voxel.get((a,h-1,b))=='air':continue
                    seen.add(k);q.append(k)
        return seen
    seen=reach(ENTRY)
    for pos in [*p['anchors'].values(),*p['pockets']]:
        assert pos in seen and ENTRY in reach(pos),pos
    assert ENTRY in reach(p['anchors']['egg'])
    with TemporaryDirectory() as directory:
        root=Path(directory); build(root)
        assert len(list(root.rglob('*.mcfunction')))>=20
        assert len(list((root/'data/origins_roost/advancement').glob('*.json')))==8
        assert not any('owz_realm ' in f.read_text() or 'experience add' in f.read_text() for f in root.rglob('*.mcfunction'))

if __name__=='__main__':
    test_party();test_blocks();print('Whiteout geometry, protected walk-out, two-player and solo model PASS')
