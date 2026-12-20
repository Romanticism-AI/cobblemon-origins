"""Checks measured reciprocal branch topology and emitted solo/duo guards."""
from argparse import ArgumentParser
from math import dist
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from fulgar_conductor_loop import NS,BEGIN,END,build,export,read_chain

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest


def check(manifest,host,canopy):
    plan,tracks,support,ret=read_chain(host,canopy,manifest.parent/'fulgar/Fulgar-Runworks-L6-Proof.json')
    assert {k:len(v)-1 for k,v in tracks.items()}=={'high':49,'low':49} and ret==19
    for k,path in tracks.items():
        assert path[0]==BEGIN and path[-1]==END
        assert all(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1 for a,b in zip(path,path[1:]))
        assert min(dist((2396,113,227),q) for q in path)>1.7
        assert len(set(tracks['high'])&set(tracks['low']))<13
    f=build(plan,tracks,support)
    def lines(k):return f[f'data/{NS}/function/{k}.mcfunction'].splitlines()
    assert lines('load')[-1]==f'function {NS}:operator/disarm'
    assert lines('operator/disarm')[0]=='scoreboard players set #armed ofl_ctl 0'
    assert lines('active')[0]==f'execute unless function {NS}:seat run return run function {NS}:lost'
    assert not any('ofl_high' in ln or 'ofl_low' in ln for ln in lines('lost'))
    assert 'ofl_stamp = @s ofl_leave' in lines('sync')[1]
    assert 'ofl_nonce = @s ocs_nonce' in lines('sync')[2]
    launch=' '.join(lines('request'))
    assert 'ofl_input matches 1 if score @s ocs_role matches 1' in launch
    assert 'ofl_input matches 2 if score @s ocs_size matches 2 if score @s ocs_role matches 2' in launch
    assert 'ofl_input matches 3 if score @s ocs_size matches 1 if score @s ofl_high = @s ocs_nonce' in launch
    seat=' '.join(lines('seat'))
    assert 'ocs_deaths = @s ocs_dm' in seat and 'Health:0.0f' in seat and 'ocs_exp > #now ocs_clock' in seat
    for i,k,rev in ((1,'high',False),(2,'low',False),(3,'low',True)):
        seq=plan[k][::-1] if rev else plan[k]
        trace=lines(f'trace/{i}')
        assert trace[0]==f'execute unless function {NS}:envelope/{k} run return run function {NS}:lost'
        for n,(x,y,z) in enumerate(seq[1:],1):
            assert f'ofl_index matches {n} positioned {x+.5} {y} {z+.5} if entity @s[distance=..1.05,nbt={{OnGround:1b}}]' in trace[n]
            assert f'block {x} {y-1} {z} minecraft:{support[x,y,z]}' in lines(f'sample/{i}/{n}')[1]
            if n<len(seq)-1:assert lines(f'accept/{i}/{n}')[0]==f'scoreboard players set @s ofl_index {n+1}'
        finish=' '.join(lines(f'accept/{i}/{len(seq)-1}'))
        assert 'ofl_done = @s ocs_nonce' in finish and 'ofl_high = @s ocs_nonce if score @s ofl_low = @s ocs_nonce' in finish
        for n in range(1,len(seq)-1):
            assert 'minecraft:text_display' in lines(f'display/{k}{n}')[-1]
    assert not any(word in v for v in f.values() for word in (' give ','setblock ','damage ',' effect ','ocs_stage 1','summon cobblemon:'))
    with TemporaryDirectory() as temp:
        d=Path(temp);rooms=load_manifest(manifest)
        for name,on in (('base',False),('variant',True)):
            room_build(d/name,rooms,verified=True,hooks=True,fulgar_loop=on)
        a,b=d/'base',d/'variant'
        changed={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file() and
                 p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changed=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/fulgar/combine','step/fulgar/prepare')},changed
        gate=[l for l in (b/'data/origins_starter/function/check.mcfunction').read_text().splitlines() if
              'ofl_done = @s ocs_nonce' in l]
        assert len(gate)==2 and all('ocs_site=5,ocs_stage=3' in l and 'ofl_stamp = @s ofl_leave' in l for l in gate)
        assert 'ofl_done = @s ocs_nonce' in (b/'data/origins_starter/function/pair/fulgar/combine.mcfunction').read_text()
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'invalid',rooms,fulgar_loop=True,**opts)
            except ValueError:pass
            else:raise AssertionError('Unreviewed controller used trace')
        export(d/'one.zip',f);export(d/'two.zip',f)
        assert (d/'one.zip').read_bytes()==(d/'two.zip').read_bytes()
    print('Exact reciprocal 49+49-edge catwalk loop, freight shortcut refused by envelope, 18 ordered feet samples, return and split roles, immutable OFF fns PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','canopy'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.canopy)
