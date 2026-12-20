"""Offline exact Reedglass gangboard-reader mechanics and optional room scope."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from reedglass_load_trial import NS,LANES,WINCH,load_inputs,build,export

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest


def check(manifest,host,head):
    tracks,audit=load_inputs(host,head,manifest.parent/'reedglass/Reedglass-Sluice-L3-Proof.json')
    assert audit=={'lengthsAndDryRecovery':{'west':(4,4,8),'east':(3,3,6)},'dryEscapeFromCombine':15,
                   'writesBlocks':False,'reward':False,'live':False}
    g=build(tracks)
    def lines(n):return g[f'data/{NS}/function/{n}.mcfunction'].splitlines()
    assert lines('load')[-1]==f'function {NS}:operator/disarm'
    assert 'score #armed owrg_ctl matches 1' in ' '.join(lines('operator/arm'))
    assert all(not any(w in v for w in ('setblock ','fill ','give ','summon ','damage ',' effect ','ocs_stage 1'))
               for v in g.values())
    plates={q for lane in LANES.values() for q in lane['plates']}
    for i,(k,seq) in enumerate(tracks.items(),1):
        bf=lines('deck/'+k)
        assert bf[0]==f'execute unless score #laid owrg_ctl matches {i} run return 0'
        assert bf[1]==f'execute unless function {NS}:fixed run return 0'
        for x,y,z in plates:
            block='dark_oak_planks' if (x,y,z) in LANES[k]['plates'] else 'air'
            assert f'execute unless block {x} {y} {z} minecraft:{block} run return 0' in bf
        trace=lines('trace/'+k)
        assert trace[:3]==[f'execute unless function {NS}:deck/{k} run return run function {NS}:broken',
                           f'execute unless function {NS}:envelope/{k} run return run function {NS}:broken',
                           f'execute if score @s ocs_size matches 2 unless function {NS}:crew/keep/{k} run return run function {NS}:broken']
        for n,(x,y,z) in enumerate(seq[1:],1):
            assert f'orl_progress matches {n} positioned {x+.5} {y} {z+.5} if entity @s[distance=..0.7,nbt={{OnGround:1b}}]' in trace[n+2]
        owner=' '.join(lines('crew/find/'+k))
        assert f'positioned {WINCH[0]+.5} {WINCH[1]} {WINCH[2]+.5} as @a[distance=..0.82' in owner
        for token in ('ocs_role=1','orl_claim = @s ocs_nonce','orl_stamp = @s orl_leave','orl_nonce = @s ocs_nonce',
                      'ocs_nonce = @a[tag=orl_cross,limit=1] ocs_nonce','ocs_group = @a[tag=orl_cross,limit=1] ocs_group'):
            assert token in owner
        assert 'orl_owner = @a[tag=orl_supervisor,limit=1] orl_leave' in ' '.join(lines('crew/keep/'+k))
        finish=' '.join(lines(f'advance/{k}/{len(seq)-1}'))
        assert f'orl_{k} = @s ocs_nonce' in finish and f'orl_pair{i} = @s orl_owner' in finish
        assert f'orl_{k} = @s ocs_nonce' in ' '.join(lines('seal'))
    assert 'orl_pair1' in ' '.join(lines('seal_pair')) and 'orl_pair2' in ' '.join(lines('seal_pair'))
    assert all(k not in ' '.join(lines('broken')) for k in ('orl_west','orl_east'))
    with TemporaryDirectory() as temp:
        d=Path(temp);rooms=load_manifest(manifest)
        for name,on in (('base',False),('optional',True)):
            room_build(d/name,rooms,verified=True,hooks=True,reedglass_load=on)
        a,b=d/'base',d/'optional'
        changed={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file() and
                 p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changed=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/reedglass/test','step/reedglass/prepare')},changed
        check=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        ours=[s for s in check if 'orl_done = @s ocs_nonce' in s]
        assert len(ours)==2 and all('ocs_site=2,ocs_stage=2' in s and 'owrg_ctl matches 1' in s for s in ours)
        assert 'orl_stamp = @s orl_leave' in (b/'data/origins_starter/function/pair/reedglass/test.mcfunction').read_text()
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'bad',rooms,reedglass_load=True,**opts)
            except ValueError:pass
            else:raise AssertionError('No unreviewed room should activate the load trial')
        export(d/'a.zip',g);export(d/'b.zip',g)
        assert (d/'a.zip').read_bytes()==(d/'b.zip').read_bytes()
    print('Exact deployed 4-/3-edge paths, all five deck and catch cells, both frozen attendance witnesses, reject wrong deck and unchanged OFF controller PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','head'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.head)
