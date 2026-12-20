"""Generated batch conservation, exact environments and optional room gate."""
from argparse import ArgumentParser
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from moraine_clarifier import NS,INITIAL,CLEAR,STATES,ST,build,audit,export

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest


def check(manifest,host,wheel):
    result=audit(host,wheel,manifest.parent/'moraine/Moraine-Intake-Geometry-Proof.json')
    assert result['paths']==result['wheel'] and not result['waterWrites'] and not result['reward']
    entries=build()
    def lines(k):return entries[f'data/{NS}/function/{k}.mcfunction'].splitlines()
    def apply(act,s):
        i=STATES.index(s)
        p=re.compile(r'^execute if score @s omc_batch matches '+str(i)+r' run return run function '+NS+r':(\S+)$')
        m=next(p.fullmatch(l) for l in lines('batch/'+act) if p.fullmatch(l))
        (target,)=lines(m[1])[0].split()[-1:]
        return STATES[int(target)]
    for action in ('coarse','fine','skim','drain'):
        for old in STATES:
            nxt=apply(action,old)
            assert 0<=nxt[2]<=old[2]
            if old[3]:assert nxt==old
            if old[0] and action=='skim':assert nxt==old
            if action=='drain' and not old[3]:assert nxt[1:3]==(1,max(0,old[2]-1))
    assert apply('fine',INITIAL)==(1,1,2,1)
    assert apply('skim',INITIAL)==INITIAL
    screened=apply('coarse',INITIAL)
    assert screened==(0,1,2,0)
    assert apply('fine',screened)==(0,0,1,0)
    assert apply('skim',apply('drain',screened))==(0,0,1,0)
    assert apply('skim',screened)==CLEAR
    assert f'omc_batch matches {STATES.index(CLEAR)}' in lines('press/judge')[2]
    assert lines('load')[-1]==f'function {NS}:operator/disarm'
    assert lines('operator/disarm')[0]=='scoreboard players set #armed omc_ctl 0'
    for k,(pad,_,fixture,mat) in ST.items():
        assert f'if entity @s[distance=..0.88] if function {NS}:geometry/{k}' in ' '.join(lines('request'))
        assert 'if score @s omc_done = @s ocs_nonce' in ' '.join(lines('request'))
        assert 'block '+' '.join(map(str,fixture))+' minecraft:'+mat in ' '.join(lines('geometry/'+k))
    duo=' '.join(lines('handoff/skim'))
    for match in ('ocs_size=2,ocs_role=1','omc_stamp = @s omc_leave','omc_nonce = @s ocs_nonce',
                  'ocs_nonce = @a[tag=omc_operator,limit=1] ocs_nonce','ocs_group = @a[tag=omc_operator,limit=1] ocs_group',
                  '#count omc_ctl matches 1','omc_attest = @a[tag=omc_operator,limit=1] omc_leave'):
        assert match in duo
    assert '#count omc_ctl matches 1' in ' '.join(lines('confirm_pair'))
    assert 'omc_leave = @a[tag=omc_operator,limit=1] omc_attest' in ' '.join(lines('confirm_pair'))
    assert 'scoreboard players reset @s omc_attest' in lines('press/fill')
    assert 'ocs_role matches 1' in lines('press/coarse')[0]
    assert 'ocs_role matches 2' in lines('press/skim')[0]
    assert all(not any(word in data for word in ('give ','summon ','setblock ','damage ',' effect ','ocs_stage 1'))
               for data in entries.values())
    with TemporaryDirectory() as d:
        d=Path(d);rooms=load_manifest(manifest)
        for name,enabled in (('default',False),('optional',True)):
            room_build(d/name,rooms,verified=True,hooks=True,moraine_clarifier=enabled)
        a,b=d/'default',d/'optional'
        changed={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file() and
                 p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changed=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/moraine/combine','step/moraine/start')},changed
        check=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        new=[l for l in check if 'omc_done = @s ocs_nonce' in l]
        assert len(new)==2 and all('ocs_site=1,ocs_stage=3' in l and 'omc_stamp = @s omc_leave' in l for l in new)
        pair=(b/'data/origins_starter/function/pair/moraine/combine.mcfunction').read_text()
        assert 'omc_done = @s ocs_nonce' in pair and 'omc_stamp = @s omc_leave' in pair
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'bad',rooms,moraine_clarifier=True,**opts)
            except ValueError:pass
            else:raise AssertionError('Unreviewed pack accepted mechanic')
        export(d/'one.zip');export(d/'two.zip')
        assert (d/'one.zip').read_bytes()==(d/'two.zip').read_bytes()
    print('96 emitted operations conserve clear volume, correct/blocked routes and recovery, frozen solo/duo, immutable surrounding room commands and deterministic OFF build PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('manifest','host','wheel'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.wheel)
