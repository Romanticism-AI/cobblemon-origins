import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'articuno'))
from stillwing_terrain import paths,read_voxels,ray,first_opaque
from emberwell import SPAWN
from cinderline_quarry import generate as cinderline, POINTS
from blackglass_hoist import generate,ENTRY,CONTROLS
from build_blackglass_pack import Balance,build

def test_voxels():
    w=generate();baseline=cinderline()
    assert w['terrain'][:282]==baseline['terrain'][:282]
    vox={tuple(b[:3]):b[3] for b in w['blocks']}
    for x,y,z,m in baseline['blocks']:
        if 44<=x<=71 and 289<=z<=328:assert vox[x,y,z]==m
    p=paths(w,SPAWN);v=read_voxels(w)
    for pos in (*POINTS.values(),ENTRY,*CONTROLS.values()):
        assert pos in p
    for pos in CONTROLS.values():
        assert ENTRY in paths(w,pos) and v(*pos)=='air' and v(pos[0],pos[1]+1,pos[2])=='air'
    stations={k:(s['x'],s['feet_y'],s['z']) for k,s in w['sites'].items()
        if k in ('kilnkeeper_shelter','blackglass_wash','blackglass_hoist')}
    assert all(pos in p and SPAWN in paths(w,pos) for pos in stations.values())
    assert all(v(x,y-1,z) not in {'water','lava','magma_block','fire'} for x,y,z in p)
    # Player eye vs actual open threshold, lintel, and obsidian face.
    assert (76,55,414) in p
    assert ray(v,(76.5,56.62,414.5),(73.5,56.6,424.5))
    assert first_opaque(v,(76.5,56.62,414.5),(74.5,60.5,422.5))[1]=='stripped_spruce_log'
    assert first_opaque(v,(93.5,53.62,385.5),(95.5,53.5,386.5))[1]=='obsidian'
    print({n:p[pos] for n,pos in {**stations,**CONTROLS}.items()})

def test_balance():
    a,b=Balance(),Balance()
    assert a.sample('glass') and a.sample('glass') and not a.sample('cinder')
    assert a.weigh()=='reset' and b.weigh()=='empty'
    assert a.sample('cinder') and a.sample('glass') and a.weigh()=='confirmed'
    assert b.sample('tuff') and b.sample('tuff') and b.weigh()=='confirmed'
    assert not a.sample('tuff') and a.weigh()=='confirmed'
    with TemporaryDirectory() as d:
        p=Path(d);build(p,ENTRY)
        assert all(json.loads((p/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]} for n in ('load','tick'))
        assert not any('experience add' in f.read_text() for f in p.rglob('*.mcfunction'))

if __name__=='__main__':
    test_voxels();test_balance()
    print('Blackglass routes, sky-facing sightlines, material access, personal balance and inert hooks PASS')
