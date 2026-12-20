"""Checks exact Cinderline evidence, generated gameplay gates and pack isolation."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from cinderline_tram_detour import NS,PADS,audit,export,build

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as build_room,load_manifest


def check(manifest,host,review):
    e=audit(host,review,manifest.parent/'cinderline/Cinderline-Quarry-L3-Proof.json')
    assert e['branches']=={'host':[2,5,5],'review':[2,5,5]}
    assert e['sourceFirstHit']==(-1731,95,1250) and not e['reward'] and not e['live']
    f=build()
    def lines(k):return f[f'data/{NS}/function/{k}.mcfunction'].splitlines()
    assert lines('load')[-1]==f'function {NS}:operator/disarm'
    assert lines('operator/disarm')[0]=='scoreboard players set #armed otr_ctl 0'
    for i,k in enumerate(PADS,1):
        x,y,z=PADS[k]
        assert any(f'otr_input matches {i} positioned {x+.5} {y} {z+.5} if entity @s[distance=..0.83]' in l
                   and f'geometry/{k}' in l for l in lines('request'))
    assert lines('ray')[1].endswith('if block ~ ~ ~ minecraft:basalt run return 1')
    assert lines('ray')[2]=='execute unless block ~ ~ ~ minecraft:air run return 0'
    assert any('anchored eyes positioned ^ ^ ^0.20' in l for l in lines('press/read'))
    assert 'otr_path matches 1' in lines('press/far')[2]
    assert 'otr_path matches 2' in lines('press/finish')[2]
    assert lines('press/wrong')[1]=='scoreboard players reset @s otr_path'
    assert not any('otr_read' in l for l in lines('press/wrong'))
    assert any('otr_read = @s ocs_nonce' in l for l in lines('press/near'))
    peer=' '.join(lines('paired'))
    for token in ('ocs_size=2,ocs_role=1','otr_stamp = @s otr_leave','otr_read = @s ocs_nonce',
                  'ocs_nonce = @a[tag=otr_runner,limit=1] ocs_nonce','ocs_group = @a[tag=otr_runner,limit=1] ocs_group',
                  '#count otr_ctl matches 1','positioned -1726.5 94 1247.5'):
        assert token in peer,token
    assert 'scoreboard players reset @s otr_done' in lines('fresh')
    assert all(not any(cmd in text for cmd in ('setblock ','summon ','give ','damage ',' effect ','ocs_stage 1'))
               for text in f.values())
    with TemporaryDirectory() as d:
        d=Path(d);rooms=load_manifest(manifest)
        for mode,value in [('default',False),('optional',True)]:
            build_room(d/mode,rooms,verified=True,hooks=True,cinderline_tram_detour=value)
        a,b=d/'default',d/'optional'
        changes={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file()
                 and p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changes=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/cinderline/test','step/cinderline/prepare')},changes
        checklines=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        added=[l for l in checklines if 'otr_done = @s ocs_nonce' in l]
        assert len(added)==2 and all('ocs_site=3,ocs_stage=2' in l and 'otr_stamp = @s otr_leave' in l for l in added)
        assert 'otr_done = @s ocs_nonce' in (b/'data/origins_starter/function/pair/cinderline/test.mcfunction').read_text()
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:build_room(d/'refuse',rooms,cinderline_tram_detour=True,**opts)
            except ValueError:pass
            else:raise AssertionError('Unreviewed controller accepted')
        export(d/'one.zip');export(d/'two.zip')
        assert (d/'one.zip').read_bytes()==(d/'two.zip').read_bytes()
        with ZipFile(d/'one.zip') as z:
            assert {n:z.read(n).decode() for n in z.namelist()}==f
    print('Cinderline exact first-hit and blocked control, two ordered shoulders, wrong-lane reset, duo ownership and disconnect, narrow optional gate, deterministic OFF pack PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','review'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.review)
