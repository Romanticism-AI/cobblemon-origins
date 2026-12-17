import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'articuno'))
from stillwing_terrain import paths,read_voxels,first_opaque,ray
from emberwell import SPAWN
from blackglass_hoist import generate as original
from ashen_crown import generate,STATIONS
from build_ashen_crown_pack import Rendezvous,build

def test_geometry():
    w=generate();baseline=original()
    assert w['terrain'][:408]==baseline['terrain'][:408]
    new={tuple(b[:3]):b[3] for b in w['blocks']}
    for x,y,z,m in baseline['blocks']:
        if 59<=x<=88 and 422<=z<=459:assert new[x,y,z]==m
    assert w['realms']['moltres']['anchor']==list(SPAWN)
    p=paths(w,SPAWN);v=read_voxels(w)
    for name,pos in STATIONS.items():
        assert pos in p and SPAWN in paths(w,pos),name
        x,y,z=pos
        assert v(x,y,z)==v(x,y+1,z)=='air'
        assert all(v(x,j,z)=='air' for j in range(y,95))
    for x,y,z in p:
        assert v(x,y-1,z) not in {'water','lava','magma_block','fire'}
    a=(77.5,69.62,603.5)
    assert ray(v,a,(77.5,69.7,617.5))
    assert first_opaque(v,a,(77.5,71.5,621.5))[1]=='polished_blackstone_bricks'
    assert first_opaque(v,a,(78.5,70.5,617.5))[1]=='orange_stained_glass'
    print({n:p[pos] for n,pos in STATIONS.items()})

def test_rendezvous():
    m=Rendezvous()
    assert m.record('W',1) and not m.record('W',2)
    assert m.record('W2',1) and m.record('E',2)
    assert not m.confirm('spectator',['W','E'],1)
    for k in ('W','W2','E'):m.hear(k)
    assert not m.confirm('W',['W'],10)
    assert not m.confirm('W2',['W'],20)
    assert not m.confirm('E',['W'],120)
    assert m.confirm('W',['E'],121)
    assert m.completions=={'W','E'}
    assert not m.confirm('W',['W2'],122)
    with TemporaryDirectory() as d:
        p=Path(d);build(p,STATIONS['lookout'])
        assert all(json.loads((p/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]} for n in ('load','tick'))
        assert not any('experience add' in f.read_text() or 'summon cobblemon:' in f.read_text() for f in p.rglob('*.mcfunction'))

if __name__=='__main__':
    test_geometry();test_rendezvous()
    print('Ashen Crown preserved approach, exact round trips to all actors, egg silhouette, two-player isolation and dormant hooks PASS')
