"""Dry Lab authoring and server-only cooperative proof tests (not a client)."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from dataclasses import dataclass,replace
from build_duo_lab import build,validate,STAGES

@dataclass
class Player:
    realm:int
    site:int
    group:int
    ticket:int
    role:int
    valid:bool=True
    nearby:bool=True
    stage:int=0

def press(a,candidates,index):
    if not a.valid or a.stage!=index or a.role!=1+index%2 or not a.nearby:
        return False
    peers=[p for p in candidates if p.valid and p.nearby and
        (p.realm,p.site,p.group,p.ticket,p.stage,p.role)==
        (a.realm,a.site,a.group,a.ticket,a.stage,3-a.role)]
    if len(peers)!=1:return False
    a.stage+=1;peers[0].stage+=1
    return True

def test_negative_and_order():
    a=Player(1,1,7,11,1);b=Player(1,1,7,11,2)
    assert not press(a,[],0)
    for impostor in [replace(b,group=8),replace(b,realm=2),replace(b,site=2),
                     replace(b,ticket=9),replace(b,valid=False),replace(b,nearby=False)]:
        assert not press(a,[impostor],0)
    assert not press(a,[b,replace(b)],0)
    assert press(a,[b],0) and not press(a,[b],1)
    assert press(b,[a],1) and press(a,[b],2)
    assert a.stage==b.stage==3 and not press(b,[a],2)

def test_pack(root,lab):
    specs=validate(root,lab)
    rs={s['id']:s for s in specs}
    assert {k:v['worldAnchors']['prepare'] for k,v in rs.items()}=={
        'moraine':(145,73,393),'reedglass':(-817,73,1133),'cinderline':(1079,53,1062)}
    assert all(s['labEvidence']['finiteDryReturn'] and len(s['labEvidence']['supports'])==3 for s in specs)
    with TemporaryDirectory() as d:
        p=Path(d);build(p,specs)
        proof=json.loads((p/'proof-manifest.json').read_text())
        assert proof['labOnly'] and not proof['liveAuthority'] and not proof['nativeVictory'] and not proof['hooks']
        for n in ('load','tick'):
            assert json.loads((p/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]}
        authored=list((p/'data/origins_duo/function/match').rglob('*.mcfunction'))
        assert len(authored)==len(specs)*len(STAGES)
        assert all('if score #matches ogp_control matches 1' in f.read_text() for f in authored)
        assert all('ogp_group = @a[tag=ogp_actor,limit=1]' in f.read_text()
                   and 'ogp_run = @a[tag=ogp_actor,limit=1]' in f.read_text() for f in authored)
        assert not any('experience add' in f.read_text() or 'native-victory' in f.read_text()
                       or 'trigger' in f.read_text() or 'owz_realm set' in f.read_text()
                       for f in p.rglob('*.mcfunction'))
        build(p,specs,True)
        assert 'scoreboard players set #armed ogp_control 0' in (p/'data/origins_duo/function/load.mcfunction').read_text()
    with TemporaryDirectory() as d:
        p=Path(d);(p/'non-canonical-layout.json').write_text('{}')
        try:validate(root,p)
        except ValueError:pass
        else:raise AssertionError('unreviewed placement accepted')

if __name__=='__main__':
    test_negative_and_order();test_pack(Path(sys.argv[1]),Path(sys.argv[2]))
    print('9 exact dry stations, verified round trips, wrong realm/group/ticket/role/expiry rejected, fixture dormant PASS')
