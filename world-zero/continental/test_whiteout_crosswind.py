import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from whiteout_crosswind import verify,build,Pair

def test_challenge():
    p=Pair(7,12,('Wall','Vault'))
    assert not p.observe('Visitor','wall',7,12)
    assert not p.observe('Wall','vault',7,12)
    assert not p.observe('Vault','vault',8,12)
    assert p.observe('Wall','wall',7,12)
    assert not p.decide('Wall','Vault','right',7,12)
    assert p.observe('Vault','vault',7,12)
    assert not p.decide('Wall','Vault','reverse',7,12)
    assert not p.decide('Wall','Other','right',7,12)
    assert not p.decide('Wall','Vault','right',7,13)
    assert not p.decide('Wall','Vault','right',7,12,near=False)
    assert p.decide('Wall','Vault','right',7,12)
    assert not p.decide('Wall','Vault','right',7,12)

def test_authoring(job,proof):
    outcome=verify(job,proof)
    assert outcome['steps_from_hall']==outcome['steps_back']=={'wall':4,'vault':5,'right':10,'reverse':11}
    assert outcome['eye_hits']['wall']['material']=='copper_block'
    assert outcome['eye_hits']['vault']['material']=='packed_ice'
    with TemporaryDirectory() as d:
        p=Path(d);build(p,outcome)
        for n in ('load','tick'):
            assert json.loads((p/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]}
        markers=(p/'data/origins_crosswind/function/markers.mcfunction').read_text().splitlines()
        labels=[line for line in markers if 'run summon text_display' in line]
        assert len(labels)==4 and all('alignment:"center"' in line for line in labels)
        functions=list(p.rglob('*.mcfunction'))
        assert not any('experience add' in f.read_text() or 'native-victory' in f.read_text()
            or 'execute in cobblemon' in f.read_text() for f in functions)
        witness=p/'data/origins_crosswind/function/event/right.mcfunction'
        assert 'owf_group = @a[tag=owf_actor' in witness.read_text()
        bad=p/'tampered-job.json';bad.write_bytes(job.read_bytes()+b' ')
        try:verify(bad,proof)
        except ValueError:pass
        else:raise AssertionError('mismatched canonical job')

if __name__=='__main__':
    test_challenge();test_authoring(Path(sys.argv[1]),Path(sys.argv[2]))
    print('Whiteout canonical hall: 4 dry two-way controls, 2 real sightlines, incorrect pair/answer/replay gates and dormant pack PASS')
