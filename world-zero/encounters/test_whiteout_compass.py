"""Exact native geometry, emitted gear arithmetic, and closed control dependencies."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from whiteout_compass import NS,PADS,HOME,TARGET,audit,export,build

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest


def check(manifest,host,wing):
    info=audit(host,wing,manifest.parent/'whiteout/Whiteout-Roost-L10-Proof.json')
    assert info['original']==info['vigilWing'] and not info['reward'] and not info['egg']
    assert info['original']['drive'][1]==10 and info['original']['crown'][-1]==143
    f=build()
    def ln(k):return f[f'data/{NS}/function/{k}.mcfunction'].splitlines()
    def motion(fn,heading):
        s=dict(zip(('intake','outlet'),heading))
        counts=[]
        for text in ln(fn):
            m=re.fullmatch(r'scoreboard players add @s owq_(intake|outlet) (\d+)',text)
            if m:s[m[1]]+=int(m[2]);counts.append(m[1])
            m=re.fullmatch(r'scoreboard players operation @s owq_(intake|outlet) %= #four owq_ctl',text)
            if m:s[m[1]]%=4;counts.append(m[1])
        assert counts
        return tuple(s.values())
    for a,b in product(range(4),repeat=2):
        assert motion('press/1',(a,b))==((a+1)%4,(b+2)%4)
        assert motion('trim',(a,b))==(a,(b-1)%4)
    s=HOME
    for k in ('press/1','press/1','trim','trim'):
        s=motion(k,s)
    assert s==TARGET and HOME!=TARGET
    x=ln('press/3')
    assert 'owq_intake matches '+str(TARGET[0]) in x[7]
    assert 'owq_outlet matches '+str(TARGET[1]) in x[8]
    assert 'if score @s ocs_size matches 1 run return run' in x[9]
    assert 'owq_peer = @a[tag=owq_reader,limit=1] owq_leave' in ' '.join(ln('coordinate'))
    assert 'owq_leave = @a[tag=owq_tester,limit=1] owq_peer' in ' '.join(ln('test_pair'))
    for call in ('coordinate','test_pair'):
        expected='owq_reader' if call=='coordinate' else 'owq_tester'
        body=' '.join(ln(call))
        assert f'ocs_group = @a[tag={expected},limit=1] ocs_group' in body
        assert f'ocs_nonce = @a[tag={expected},limit=1] ocs_nonce' in body
        assert 'owq_stamp = @s owq_leave' in body and '#count owq_ctl matches 1' in body
    assert 'scoreboard players reset @s owq_peer' in ln('home')
    assert 'owq_stamp = @s owq_leave' in ln('sync')[1]
    assert ln('load')[-1]==f'function {NS}:operator/disarm'
    assert 'type=minecraft:text_display,tag=owq.review' in ln('clean')[0]
    for k,(_,label) in PADS.items():
        assert label in ln('display/'+k)[-1]
    assert all(not any(t in payload for t in ('give ','setblock ','effect ','damage ','summon cobblemon:','-614 163 -2253'))
               for payload in f.values())
    with TemporaryDirectory() as tmp:
        d=Path(tmp);rooms=load_manifest(manifest)
        for mode,on in [('base',False),('opt',True)]:room_build(d/mode,rooms,verified=True,hooks=True,whiteout_compass=on)
        a,b=d/'base',d/'opt'
        changed={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file() and
                 p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changed=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/whiteout/combine','step/whiteout/test')},changed
        x=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        selected=[y for y in x if 'owq_done = @s ocs_nonce' in y]
        assert len(selected)==2 and all('ocs_site=7,ocs_stage=3' in y and 'owq_stamp = @s owq_leave' in y for y in selected)
        assert 'owq_done = @s ocs_nonce' in (b/'data/origins_starter/function/pair/whiteout/combine.mcfunction').read_text()
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'bad',rooms,whiteout_compass=True,**opts)
            except ValueError:pass
            else:raise AssertionError('Unreviewed controller accepted')
        export(d/'a.zip');export(d/'b.zip')
        assert (d/'a.zip').read_bytes()==(d/'b.zip').read_bytes()
    print('32 emitted modulo transitions, exact Whiteout bearings and dry paths, disconnect-aware duo and isolated OFF build PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','wing'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.wing)
