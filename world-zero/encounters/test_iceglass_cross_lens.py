"""Inspect real generated commands and unchanged historical configuration."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from iceglass_cross_lens import SIG,NS,WINDOW,audit,build,export

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as build_room, load_manifest


def check(manifest,host,review):
    result=audit(host,review,manifest.parent/'iceglass/Iceglass-Relay-Geometry-Proof.json')
    assert result['geometry']==result['reviewGeometry']=={'west':[22,11,40],'east':[22,11,40]}
    assert not any(result[k] for k in ('nativeAuthority','nativeVictory','liveInstalled','reward'))
    f=build()
    def get(n):
        return f[f'data/{NS}/function/{n}.mcfunction'].splitlines()
    assert get('load')[-1]==f'function {NS}:operator/disarm'
    assert get('operator/disarm')[0]=='scoreboard players set #armed oir_ctl 0'
    for side,i in [('west',1),('east',2)]:
        x,y,z=SIG[side]
        assert any(f'oir_press matches {i} positioned {x+.5} {y} {z+.5} if entity @s[distance=..0.9]' in ln
                   and f'geometry/{side}' in ln for ln in get('request'))
        assert get(f'geometry/{side}')[:2]==[
          f'execute unless loaded {x} {y} {z} run return 0',
          f'execute unless block {x} {y-1} {z} minecraft:polished_tuff run return 0']
        assert get(f'geometry/{side}')[-2]==f'execute unless block {x} {y+3} {z} minecraft:sea_lantern run return 0'
    seat=' '.join(get('seat'))
    for witness in ('owz_realm=1','ocs_site=4','ocs_stage=2','ocs_deaths = @s ocs_dm','gamemode=adventure','OnGround:1b',
                    'Health:0.0f','ocs_exp > #now ocs_clock','origins_starter:authority/read'):
        assert witness in seat,witness
    assert get('press/west')[0]=='execute unless score @s ocs_size matches 1 run return 0'
    east=get('press/east')
    assert 'ocs_role matches 2' in east[0]
    assert 'oir_pulse = @s ocs_nonce' in east[2]
    assert f'score #elapsed oir_ctl matches 0..{WINDOW-1}' in east[-2]
    assert east[-1]==f'function {NS}:settled'
    assert get('vent')[:2]==['scoreboard players reset @s oir_pulse','scoreboard players reset @s oir_began']
    paired=' '.join(get('paired'))
    for witness in ('positioned -1455.5 123 -1889.5 as @a[distance=..0.9',
                    'ocs_size=2,ocs_role=1','ocs_nonce = @a[tag=oir_actor,limit=1] ocs_nonce',
                    'ocs_group = @a[tag=oir_actor,limit=1] ocs_group','#count oir_ctl matches 1',
                    'geometry/west',f'if function {NS}:seat'):
        assert witness in paired,witness
    assert '#count oir_ctl matches 1' in get('paired')[5]
    assert all(not any(cmd in text for cmd in ('setblock ','summon ','give ','damage ',' effect ','ocs_stage 1'))
               for text in f.values())
    with TemporaryDirectory() as d:
        d=Path(d);rooms=load_manifest(manifest)
        for mode,value in [('default',False),('optional',True)]:
            build_room(d/mode,rooms,verified=True,hooks=True,iceglass_cross_lens=value)
        a,b=d/'default',d/'optional'
        changes={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file()
                 and p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changes=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/iceglass/test','step/iceglass/prepare')},changes
        check=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        added=[line for line in check if 'oir_done = @s ocs_nonce' in line]
        assert len(added)==2 and all('ocs_site=4,ocs_stage=2' in ln for ln in added)
        peer=(b/'data/origins_starter/function/pair/iceglass/test.mcfunction').read_text()
        assert peer.count('oir_done = @s ocs_nonce')==1
        assert check[-1]==(a/'data/origins_starter/function/check.mcfunction').read_text().splitlines()[-1]
        for name,flag in [('fixture',{'verified':False,'hooks':False}),
                          ('archived',{'verified':True,'hooks':True,'archive_presentation':True})]:
            try:build_room(d/name,rooms,iceglass_cross_lens=True,**flag)
            except ValueError:pass
            else:raise AssertionError(name+' must refuse the optional gate')
        export(d/'one.zip');export(d/'two.zip')
        assert (d/'one.zip').read_bytes()==(d/'two.zip').read_bytes()
        with ZipFile(d/'one.zip') as z:
            assert {n:z.read(n).decode() for n in z.namelist()}==f
    print('Exact two-lens geometry, blocked-pad negative, serialized guarded solo clock and duo identity, narrow optional controller, and deterministic OFF ZIP passed.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','review'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.review)
