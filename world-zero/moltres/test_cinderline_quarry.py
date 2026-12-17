from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'articuno'))
from stillwing_terrain import paths,read_voxels
from emberwell import SPAWN
from ashford_descent import generate as ashford
from cinderline_quarry import generate,ENTRY,POINTS
from build_cinderline_pack import Survey,build,EVIDENCE

def test_quarry():
    w=generate();baseline=ashford();reach=paths(w,SPAWN); v=read_voxels(w)
    assert w['terrain'][:248]==baseline['terrain'][:248]
    assert w['realms']['moltres']['anchor']==list(SPAWN)
    assert ENTRY in reach
    for n,p in POINTS.items():
        assert p in reach and ENTRY in paths(w,p),n
        x,y,z=p
        assert v(x,y,z)==v(x,y+1,z)=='air'
    x,y,z=POINTS['vent_sightline']
    assert all(v(x,h,z)=='air' for h in range(y,80))
    assert not any(v(x,y-1,z) in {'lava','magma_block','water','fire'} for x,y,z in reach)
    print({'entry':reach[ENTRY],**{n:reach[p] for n,p in POINTS.items()}})

def test_survey():
    a,b=Survey(),Survey()
    assert a.inspect('vent_sightline')=='recorded'
    assert a.inspect('survey_desk')=='no-change'
    for n in reversed(EVIDENCE):assert a.inspect(n)=='recorded'
    assert a.inspect('survey_desk')=='confirmed' and not b.confirmed
    assert b.inspect('survey_desk')=='no-change'
    with TemporaryDirectory() as d:
        root=Path(d);build(root,ENTRY)
        assert all(json.loads((root/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]} for n in ('tick','load'))
        assert not any('experience add' in f.read_text() for f in root.rglob('*.mcfunction'))

if __name__=='__main__':
    test_quarry();test_survey()
    print('Cinderline provenance, return, open vent, isolated survey and inert hooks PASS')
