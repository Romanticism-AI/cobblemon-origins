from collections import deque
from iceglass_dungeon import ENTRY, RelayState, architecture, PATTERNS
from build_iceglass_pack import pack
from tempfile import TemporaryDirectory
from pathlib import Path

def test_two_players():
    a,b=RelayState(),RelayState()
    assert a.exit()==b.exit()=='walk-out'
    for n in PATTERNS:
        assert a.submit()=='unbalanced'
        for i in range(4):
            if n>>i&1:a.wheel(i)
        outcome=a.submit()
    assert outcome=='first-clear' and a.submit()=='complete'
    assert b.stage==b.mask==0 and not b.paid
    assert a.exit()=='walk-out'
    restored=RelayState(**vars(a))
    assert restored.submit()=='complete' and restored.paid

def test_actual_blocks():
    v={(x,y,553):'air' for x in range(212,217) for y in range(79,83)}
    p=architecture(lambda x,y,z,m:v.__setitem__((x,y,z),m),lambda x,z:86)
    def walks(start):
        q=deque([start]); seen={start}
        while q:
            x,y,z=q.popleft()
            for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                for j in (y,y+1,y-1):
                    s=a,j,b
                    if (s not in seen and v.get(s)=='air' and v.get((a,j+1,b))=='air'
                            and v.get((a,j-1,b))!='air'):
                        seen.add(s);q.append(s)
        return seen
    seen=walks(ENTRY)
    for group in p.values():
        for xyz in group:
            x,y,z=xyz
            approach=(x+1,y,z)
            assert approach in seen and ENTRY in walks(approach),xyz
    assert all(194<=x<=235 and 60<=y<=86 and 553<=z<=604 for x,y,z in v)
    with TemporaryDirectory() as d:
        pack(Path(d),ENTRY,'south')
        files=list(Path(d).rglob('*.mcfunction'))
        assert len(files)==17
        assert 'scoreboard players set @s oire_paid 1' in next(f for f in files if f.name=='reward.mcfunction').read_text()

if __name__=='__main__':
    test_two_players()
    test_actual_blocks()
    print('Iceglass exact blocks, two-player state and addon generation PASS')
