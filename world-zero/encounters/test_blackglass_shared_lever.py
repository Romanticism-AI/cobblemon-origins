"""Exact physical and command tests for the optional two-seat balance variant."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from blackglass_balance import NS,BASKET,BRAKES,pack,write,verify_shared_native


def check(job,proof,host,crane,original):
    evidence=verify_shared_native(host,crane)
    assert evidence['poses']['basket']==BASKET and evidence['poses']['eastBrake']==BRAKES[1][0]
    assert not evidence['worldWrites'] and not evidence['reward']
    graph=evidence['dryReciprocalEdges']
    assert all(graph[i][j]==graph[j][i] for i,j in product(range(len(graph)),repeat=2))
    shared=pack(job,proof,shared_native=(host,crane))
    legacy=pack(job,proof)
    assert {k for k in legacy if shared[k]!=legacy[k]}=={
      'origins-blackglass-balance.json',*(f'data/{NS}/function/{n}.mcfunction' for n in
        ('use/inspect','use/glass','use/tuff','use/clinker','use/weigh','player'))}
    def ln(name):return shared[f'data/{NS}/function/{name}.mcfunction'].splitlines()
    def compare(n,left,right):
        actual={'#left':0,'#right':0};weights={'@a[tag=obhb_basket,limit=1]':left,'@s':right}
        for row in ln(f'shared/compare/{n}'):
            m=re.fullmatch(r'scoreboard players operation (\S+) obhb_gate (=|\+=) (\S+) obhb_mass',row)
            if m:
                k,op,actor=m.groups()
                actual[k]=(0 if op=='=' else actual[k])+weights[actor]
                continue
            if row.startswith('execute if score #left obhb_gate = #right obhb_gate'):
                if actual['#left']==actual['#right']:return True
                continue
            assert row==f'function {NS}:shared/reset'
            return False
    assert [(i,j) for i,j in product(range(1,4),repeat=2) if compare(1,i,j)]==[(1,2)]
    assert [(i,j) for i,j in product(range(1,4),repeat=2) if compare(2,i,j)]==[(2,1)]
    for material in ('glass','tuff','clinker'):
        lines=ln('use/'+material)
        assert any('ocs_size matches 2 if score @s obhb_pieces matches 1..' in l for l in lines)
    for n,(p,_) in BRAKES.items():
        x,y,z=p
        assert f'execute unless block {x} {y-1} {z} minecraft:blackstone run return 0' in ln(f'shared/stance/{n}')
        scope=' '.join(ln(f'shared/test/{n}'))
        for token in ('ocs_size=2,ocs_role=1,ocs_stage=3','obhb_seen = @s obhb_left','obhb_nonce = @s ocs_nonce',
                      'obhb_pieces matches 1','obhb_mass matches 1..3','ocs_nonce = @a[tag=obhb_brake,limit=1] ocs_nonce',
                      'ocs_group = @a[tag=obhb_brake,limit=1] ocs_group','#count obhb_gate matches 1'):
            assert token in scope
    assert 'ocs_role matches 2' in ln('shared/weigh')[0]
    assert ln('load')[-1]==f'function {NS}:operator/disarm'
    assert ln('operator/disarm')[0]=='scoreboard players set #armed obhb_gate 0'
    assert ln('shared/reset')[:2]==[f'execute as @a[tag=obhb_basket,limit=1] run function {NS}:basket/clear',
                                  f'function {NS}:basket/clear']
    assert 'obhb_done = @s ocs_nonce' in ln('shared/credit')[0]
    assert all(not any(word in body for word in ('setblock ','summon ','give ','damage ','effect ','ocs_stage 1'))
               for body in shared.values())
    with TemporaryDirectory() as t:
        d=Path(t)
        write(job,proof,d/'legacy.zip')
        assert (d/'legacy.zip').read_bytes()==original.read_bytes()
        for name in ('a.zip','b.zip'):write(job,proof,d/name,shared_native=(host,crane))
        assert (d/'a.zip').read_bytes()==(d/'b.zip').read_bytes()
        with ZipFile(d/'a.zip') as z:
            assert {n:z.read(n).decode() for n in z.namelist()}==shared
    print('Exact original and Crane pads and routes, both 9-combination torque cases, authentic paired checks, deterministic OFF archive, legacy bytes identical PASS')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('job','proof','host','crane','original'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();check(a.job,a.proof,a.host,a.crane,a.original)
