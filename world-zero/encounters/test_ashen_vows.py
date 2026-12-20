"""Pure command-state execution and geometry for the exact OFF Pledges pack."""
from argparse import ArgumentParser
from itertools import permutations
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from ashen_vows import NS,SYMBOLS,PADS,audit,build,export

sys.path.insert(0,str(Path(__file__).with_name('starter')))
from build_starter import build as room_build,load_manifest


def check(manifest,host,apse):
    result=audit(host,apse,manifest.parent/'ashencrown/Ashen-Crown-L10-Proof.json')
    assert result['paths'][0]==result['paths'][1] and not result['daisWrites'] and not result['reward']
    g=build()
    def ln(n):return g[f'data/{NS}/function/{n}.mcfunction'].splitlines()
    def act(route,step,k):
        for l in ln('try/'+k):
            m=re.fullmatch(r'execute if score @s oav_route matches (\d) if score @s oav_step matches (\d) run return run function .+:success/(\d)',l)
            if m and (int(m[1]),int(m[2]))==(route,step):
                return int(ln('success/'+m[3])[0].rsplit(' ',1)[1])
            if l==f'function {NS}:reset':
                return int(ln('reset')[0].rsplit(' ',1)[1])
        raise AssertionError(l)
    wins={}
    for route in (1,2):
        wins[route]=[]
        for order in permutations(SYMBOLS):
            step=0
            for k in order:step=act(route,step,k)
            if step==3:wins[route].append(order)
        assert act(route,0,'feather')==0
    assert wins=={1:[('stone','feather','ember')],2:[('ember','stone','feather')]}
    assert act(1,1,'stone')==0 and act(2,2,'ember')==0
    assert not any('oav_route' in l or 'oav_vault' in l or 'oav_done' in l for l in ln('reset'))
    assert 'ocs_role matches 1' in ln('press/1')[0]
    assert 'ocs_role matches 2' in ln('press/3')[0]
    for k in SYMBOLS:
        l=' '.join(ln('paired/'+k))
        for t in ('ocs_role=2,ocs_stage=3','oav_vault = @s ocs_nonce','oav_nonce = @s ocs_nonce',
                  'oav_stamp = @s oav_leave','#count oav_ctl matches 1',
                  'ocs_group = @a[tag=oav_actor,limit=1] ocs_group','oav_peer = @a[tag=oav_reader,limit=1] oav_leave'):
            assert t in l,t
    assert 'oav_done = @s ocs_nonce' in ' '.join(ln('success/2'))
    assert ln('load')[-1]==f'function {NS}:operator/disarm'
    assert 'type=minecraft:text_display,tag=oav.review' in ln('clean')[0]
    for k,(_,_,label) in PADS.items():
        assert label in ln('display/'+k)[-1]
    assert not any(k in v for v in g.values() for k in ('give ','setblock ','damage ',' effect ','summon cobblemon:','204 162 2147'))
    with TemporaryDirectory() as temp:
        d=Path(temp);rooms=load_manifest(manifest)
        for k,on in (('base',False),('opt',True)):
            room_build(d/k,rooms,verified=True,hooks=True,ashen_vows=on)
        a,b=d/'base',d/'opt'
        changes={p.relative_to(a).as_posix() for p in a.rglob('*') if p.is_file()
                 and p.read_bytes()!=(b/p.relative_to(a)).read_bytes()}
        assert changes=={f'data/origins_starter/function/{p}.mcfunction' for p in
                        ('check','pair/ashencrown/combine','step/ashencrown/start')},changes
        new=(b/'data/origins_starter/function/check.mcfunction').read_text().splitlines()
        guards=[l for l in new if 'oav_done = @s ocs_nonce' in l]
        assert len(guards)==2 and all('ocs_site=9,ocs_stage=3' in l and 'oav_stamp = @s oav_leave' in l for l in guards)
        assert 'oav_stamp = @s oav_leave' in (b/'data/origins_starter/function/pair/ashencrown/combine.mcfunction').read_text()
        for opts in ({'verified':False,'hooks':False},{'verified':True,'hooks':True,'archive_presentation':True}):
            try:room_build(d/'bad',rooms,ashen_vows=True,**opts)
            except ValueError:pass
            else:raise AssertionError('Unreviewed pack accepted mechanic')
        export(d/'first.zip');export(d/'again.zip')
        assert (d/'first.zip').read_bytes()==(d/'again.zip').read_bytes()
    print('Two unique solutions over 12 emitted permutations, prefix-only reset, same-session duo and unchanged guardian/dais, OFF command and terrain constraints PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('manifest','host','apse'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.manifest,a.host,a.apse)
