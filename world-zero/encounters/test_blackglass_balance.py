"""Exact canonical pack and fixture-state checks; no server or client boot."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from blackglass_balance import JOB, MASS, NS, PROOF, STANDS, outcome, pack, write
from build_starter import build, fixture_rooms, load_manifest

DIR='data/'+NS+'/function/'


def primitive():
    valid={pair for pair in product(MASS,repeat=2)
           if outcome(2,sum(MASS[k] for k in pair))=='balanced'}
    assert valid=={('glass','clinker'),('clinker','glass'),('tuff','tuff')}
    assert outcome(1,4)=='incomplete'
    assert outcome(3,4)=='incomplete'
    assert outcome(2,3)=='emptied'
    with TemporaryDirectory() as t:
        try:build(Path(t),fixture_rooms(),blackglass_balance=True)
        except ValueError:pass
        else:raise AssertionError('unreviewed room compiler allowed Blackglass gate')


class Basket:
    """Interpret the emitted trigger dispatch and basket commands, not the terrain predicates."""
    def __init__(self,f,nonce):
        self.fn=f
        self.score={'ocs_nonce':nonce,'obhb_pieces':0,'obhb_mass':0,'obhb_inspect':0,'obhb_done':0}
        self.station='none'

    def click(self,button,station):
        self.score['obhb_input']=button
        self.station=station
        return self.run('request')

    def run(self,name):
        if name.startswith('stance/'):return int(name[7:]==self.station)
        for line in self.fn(name).splitlines():
            r=self.line(line)
            if r is not None:return r
        return 1

    def line(self,line):
        if m:=re.fullmatch(r'execute (if|unless) (.+?) run (.+)',line):
            want,condition,then=m.groups()
            if condition.startswith('function '+NS+':'):
                matched=self.run(condition.split(':',1)[1])==1
            elif a:=re.fullmatch(r'score @s (\w+) = @s (\w+)',condition):
                matched=self.score.get(a[1])==self.score.get(a[2]) and a[1] in self.score
            elif a:=re.fullmatch(r'score @s (\w+) matches (\d+)(\.\.)?',condition):
                n=self.score.get(a[1])
                matched=n is not None and (n>=int(a[2]) if a[3] else n==int(a[2]))
            else:raise AssertionError(condition)
            if matched==(want=='if'):return self.line(then)
        elif line.startswith('return run '):
            inner=line[11:]
            if inner.startswith('function '+NS+':'):return self.run(inner.split(':',1)[1])
            assert inner.startswith('tellraw ')
            return 1
        elif m:=re.fullmatch(r'return (0|1)',line):return int(m[1])
        elif m:=re.fullmatch(r'scoreboard players (set|add) @s (\w+) (\d+)',line):
            self.score[m[2]]=int(m[3])+(self.score.get(m[2],0) if m[1]=='add' else 0)
        elif m:=re.fullmatch(r'scoreboard players operation @s (\w+) = @s (\w+)',line):
            self.score[m[1]]=self.score[m[2]]
        elif line.startswith('function '+NS+':'):
            self.run(line.split(':',1)[1])
        else:assert line.startswith('tellraw '),line

    def basket(self):
        return self.score['obhb_pieces'],self.score['obhb_mass']


def play(f):
    a,b=Basket(f,41),Basket(f,41)
    a.click(2,'glass')
    assert a.basket()==(0,0)
    a.click(1,'inspect')
    b.click(1,'inspect')
    a.click(2,'tuff')  # wrong stand
    assert a.basket()==(0,0)
    a.click(2,'glass')
    a.click(5,'weigh') # one sample remains in the basket
    assert a.basket()==(1,1) and not a.score['obhb_done']
    a.click(2,'glass')
    a.click(5,'weigh')
    assert a.basket()==(0,0) and not a.score['obhb_done']
    a.click(2,'glass')
    a.click(4,'clinker')
    a.click(3,'tuff') # need to weigh or clear before a third piece
    assert a.basket()==(2,4)
    a.click(5,'weigh')
    assert a.score['obhb_done']==41 and not b.score['obhb_done'] and b.basket()==(0,0)
    b.click(3,'tuff')
    b.click(3,'tuff')
    b.click(5,'weigh')
    assert b.score['obhb_done']==41
    a.click(3,'tuff')
    assert a.basket()==(0,0)


def exact(inputs):
    d=inputs/'blackglass'
    job=d/'Blackglass-Hoist-L6-Sparse-Job.json'
    proof=d/'Blackglass-Hoist-L6-Proof.json'
    assert sha256(job.read_bytes()).hexdigest()==JOB
    assert sha256(proof.read_bytes()).hexdigest()==PROOF
    files=pack(job,proof)
    def f(k):return files[DIR+k+'.mcfunction']
    play(f)
    assert 'scoreboard players set #armed obhb_gate 1' in f('operator/arm')
    assert 'scoreboard players set #armed obhb_gate 0' in f('operator/disarm')
    assert '#room_blackglass ocs_ctl matches 1' in f('scope')
    assert 'Health:0.0f' in f('scope') and 'DeathTime:0s' in f('scope')
    assert 'ocs_nonce = @s ocs_seen' in f('scope')
    assert 'scoreboard players reset @a[scores={obhb_input=1..}] obhb_input' in f('tick')
    assert f('player').index('obhb_seen = @s obhb_left')<f('player').index('function '+NS+':request')
    for action,(feet,mat,num,label) in STANDS.items():
        x,y,z=feet
        stance=f('stance/'+action)
        assert f'x={x+.5},y={y},z={z+.5},distance=..0.85,nbt={{OnGround:1b}}' in stance
        assert f'block {x} {y-1} {z} minecraft:{mat}' in stance
        assert f'/trigger obhb_input set {num}' in f('hint/'+action)
        assert label in f('hint/'+action)
        assert f'function {NS}:stance/{action}' in f('use/'+action).splitlines()[0]
    for k,v in MASS.items():
        got=f('use/'+k)
        assert got.index('obhb_pieces matches 2..')<got.index('players add @s obhb_pieces 1')
        assert f'players add @s obhb_mass {v}' in got
    weigh=f('use/weigh')
    assert weigh.index('obhb_pieces matches 2')<weigh.index('obhb_mass matches 4')<weigh.index('players operation @s obhb_done = @s ocs_nonce')
    assert ':basket/clear' in f('imbalanced')
    assert not re.search(r'\brun (?:give|loot|summon|kill|setblock|fill|tp|damage|effect|clear)\b',
                         '\n'.join(files.values()))
    with TemporaryDirectory() as t:
        t=Path(t)
        tampered=t/'broken.json'
        tampered.write_bytes(job.read_bytes()+b' ')
        try:pack(tampered,proof)
        except ValueError:pass
        else:raise AssertionError('unreviewed geometry accepted')
        for path in (t/'a.zip',t/'b.zip'):write(job,proof,path)
        assert (t/'a.zip').read_bytes()==(t/'b.zip').read_bytes()
        rooms=load_manifest(inputs/'Starter-Placement-Manifest.json')
        default=t/'normal'
        alternate=t/'calibration'
        build(default,rooms,verified=True,hooks=True)
        build(alternate,rooms,verified=True,hooks=True,blackglass_balance=True)
        changed=[]
        for path in default.rglob('*.mcfunction'):
            rel=path.relative_to(default)
            a,b=path.read_text(),(alternate/rel).read_text()
            if a!=b:changed.append(rel.as_posix())
        assert set(changed)=={'data/origins_starter/function/check.mcfunction',
                              'data/origins_starter/function/pair/blackglass/combine.mcfunction'}
        check=(alternate/'data/origins_starter/function/check.mcfunction').read_text()
        binding='if score #armed obhb_gate matches 1 if score @s obhb_done = @s ocs_nonce if score @s obhb_seen = @s obhb_left'
        actor=[line for line in check.splitlines() if line.endswith(('step/blackglass/combine','pair/blackglass/combine'))]
        assert len(actor)==2 and all(binding in line for line in actor)
        peer=(alternate/'data/origins_starter/function/pair/blackglass/combine.mcfunction').read_text()
        assert binding in next(line for line in peer.splitlines() if line.startswith('execute at @s as @a['))
    print('Blackglass 2+2 and 1+3, exact five footholds and unmodified exits, reset, retry, both seat guards, and reproducible OFF packs PASS')


if __name__=='__main__':
    primitive()
    if len(sys.argv)>1:exact(Path(sys.argv[1]))
