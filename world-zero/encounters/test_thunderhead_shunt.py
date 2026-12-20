"""Verify actual emitted Thunderhead shunt cases and optional pack isolation."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from thunderhead_shunt import PADS,NS,audit,build,export

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest

COND=re.compile(r'if score (#high|#low|@s) (?:ots_ctl|ots_plan) matches (-?\d+)')


def resolve(lines,plan,high,low):
    """Run the concrete generated finite table, not a duplicate model."""
    current={'#high':high,'#low':low,'@s':plan}
    for l in lines:
        if l.startswith('execute '):
            cond,action=l.removeprefix('execute ').split(' run return run ')
            pairs=list(COND.finditer(cond))
            assert pairs and ' '.join(p.group() for p in pairs)==cond
            if not all(current[p[1]]==int(p[2]) for p in pairs):continue
        else:action=l
        if 'No Vane test' in action:return 'no-high'
        if 'No Lee test' in action:return 'no-low'
        if 'Open feed:' in action:return 'both-open'
        if 'Wrong heading:' in action:return 'wrong'
        if action==f'function {NS}:trip':return 'trip'
        if action==f'function {NS}:finish':return 'finish'
        raise AssertionError(action)
    raise AssertionError('Unknown state')


def check(manifest,original,crown):
    fact=audit(original,crown,manifest.parent/'thunderhead/Thunderhead-Array-L10-Proof.json')
    assert fact['geometry']['original']==fact['geometry']['crown']
    commands=build()
    def lines(k):return commands[f'data/{NS}/function/{k}.mcfunction'].splitlines()
    expected_1=['no-high','no-high','no-high','no-low','both-open','wrong','no-low','finish','trip']
    expected_2=['no-high','no-high','no-high','no-low','both-open','finish','no-low','wrong','trip']
    for plan,expect in ((1,expected_1),(2,expected_2)):
        assert [resolve(lines('evaluate'),plan,*s) for s in product((-1,0,1),repeat=2)]==expect
    assert lines('trip')[:3]==['scoreboard players reset @s ots_high','scoreboard players reset @s ots_low',
                              'execute as @a[tag=ots_peer,limit=1] run scoreboard players reset @s ots_high']
    assert lines('load')[-1]==f'function {NS}:operator/disarm'
    assert lines('operator/disarm')[0]=='scoreboard players set #armed ots_ctl 0'
    assert lines('operator/disarm')[-1]==f'function {NS}:clean'
    assert 'type=minecraft:text_display,tag=ots.review' in lines('clean')[0]
    launch=' '.join(lines('paired'))
    for word in ('ots_stamp = @s ots_leave','ots_nonce = @s ocs_nonce','ocs_role=2,ocs_stage=3',
                 'ocs_nonce = @a[tag=ots_actor,limit=1] ocs_nonce','ocs_group = @a[tag=ots_actor,limit=1] ocs_group',
                 '#count ots_ctl matches 1'):
        assert word in launch
    for stage in ('3','4'):
        assert 'ocs_role matches 2' in lines('press/'+stage)[0]
    for stage in ('1','2','5','6','7'):
        assert 'ocs_role matches 1' in lines('press/'+stage)[0]
    for k,((x,y,z),mat,label) in PADS.items():
        assert lines('geometry/'+k)[1]==f'execute unless block {x} {y-1} {z} minecraft:{mat} run return 0'
        assert 'minecraft:text_display' in lines('display/'+k)[-1] and label in lines('display/'+k)[-1]
    assert all(not any(cmd in s for cmd in ('setblock ', 'summon minecraft:lightning_bolt', 'give ', 'damage ', ' effect '))
               for s in commands.values())
    with TemporaryDirectory() as d:
        d=Path(d);rooms=load_manifest(manifest)
        for k,on in (('base',False),('opt',True)):
            room_build(d/k,rooms,verified=True,hooks=True,thunderhead_shunt=on)
        a,b=d/'base',d/'opt'
        changes={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file()
                 and p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changes=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/thunderhead/combine','step/thunderhead/test')},changes
        new=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        guards=[l for l in new if 'ots_done = @s ocs_nonce' in l]
        assert len(guards)==2 and all('ocs_site=8,ocs_stage=3' in l and 'ots_stamp = @s ots_leave' in l for l in guards)
        pair=(b/'data/origins_starter/function/pair/thunderhead/combine.mcfunction').read_text()
        assert 'ots_stamp = @s ots_leave' in pair
        for options in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'invalid',rooms,thunderhead_shunt=True,**options)
            except ValueError:pass
            else:raise AssertionError('Unreviewed controller variant accepted')
        export(d/'left.zip');export(d/'right.zip')
        assert (d/'left.zip').read_bytes()==(d/'right.zip').read_bytes()
    print('18 exact emitted branch outcomes, real pad and dry-return checks, local display cleanup, frozen cooperative witnesses, and narrow OFF gate PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','original','crown'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.original,a.crown)
