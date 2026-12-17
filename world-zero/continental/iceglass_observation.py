"""Optional private Iceglass lens exercise: inspect two physical lenses, align, no rewards."""
import argparse,json,math
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

NS='origins_iceglass_optics'
OBJ={name:'owio_'+old for name,old in dict(gate='gate',use='use',stage='stage',time='time',
    cooldown='cd',cast='cast',result='ok',site='site',request='req',west='west',
    east='east',wread='wr',eread='er').items()}
# Pinned dry feet, exact authored floor, physical target and expected material.
POINTS={
 'ground':((-1448,123,-1902),'andesite',(-1447,124,-1902),'cyan_terracotta'),
 'west':((-1456,123,-1890),'polished_tuff',(-1457,124,-1890),'copper_block'),
 'east':((-1444,123,-1890),'polished_tuff',(-1443,124,-1890),'copper_block'),
 'rail':((-1430,125,-1870),'andesite',(-1431,126,-1869),'copper_block'),
}
TIME=1800
COOLDOWN=25
STEPS=24
STEP=.2
PIN='4c3ba5635d82aa3103c10da0bfd79569a456e24cdf893c3839534e4318276c84'

def audit(geometry,proof):
    raw=geometry.read_bytes();digest=sha256(raw).hexdigest()
    p=json.loads(proof.read_bytes());g=json.loads(raw)
    if (digest!=PIN or digest!=p.get('job_sha256') or p.get('schema')!='origins.world-zero.iceglass-relay-canonical.v1'
            or g['job_id']!='iceglass_relay' or g['mask_sha256']!=p['mask_sha256']):
        raise ValueError('Expected the exact surveyed canonical Iceglass terrain job and proof')
    cells={(c['cx']*16+x,y,c['cz']*16+z):m for c in g['chunks']
           for x,z,a,b,m in c['columns'] for y in range(a,b+1)}
    result={}
    for name,(feet,block,target,mat) in POINTS.items():
        x,y,z=feet
        assert cells.get((x,y-1,z))==block and all((x,y+h,z) not in cells for h in (0,1))
        assert cells.get(target)==mat
        fx,fy,fz=target
        aimed=[]
        # Take allowed eyes center and a narrow left/right pair, not a single
        # perfect pixel. Reproduce the datapack step size before first solid.
        for dx,dz in ((0,0),(.18,.13),(-.18,-.13)):
            eye=(x+.5+dx,y+1.62,z+.5+dz)
            direction=[(u+.5)-v for u,v in zip(target,eye)]
            L=math.sqrt(sum(v*v for v in direction))
            v=[a/L for a in direction]
            trace=[tuple(math.floor(a+STEP*i*b) for a,b in zip(eye,v)) for i in range(STEPS+1)]
            hit=next((q for q in trace if q in cells),None)
            assert hit==target, (name,eye,hit,target)
            aimed.append(round(len(trace[:trace.index(hit)])*STEP,2))
        result[name]=dict(standing=feet,support=block,first_solid=target,target_material=mat,
                          sampled_ray_distances=aimed)
    return dict(site='Iceglass Relay',geometry_sha256=digest,exact_eye_traces=result,
                command_parser_run=False,live_test=False,rewards_added=False)

def bname(m):return 'minecraft:'+m
def xyz(q):return ' '.join(map(str,q))
def obj(k):return OBJ[k]
def set_(k,n,who='@s'):return f'scoreboard players set {who} {obj(k)} {n}'
def zero(k):return set_(k,0)
def matches(k,n,who='@s'):return f'score {who} {obj(k)} matches {n}'
def op(a,s,b):return f'scoreboard players operation @s {obj(a)} {s} @s {obj(b)}'
def same(a,b):return f'score @s {obj(a)} = @s {obj(b)}'
def call(k):return f'function {NS}:{k}'
def txt(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
def rr(k):return 'return run '+call(k)
def messages(s):return (txt(s),'return 1')

def make_files():
    out={}
    def js(k,d):out[k]=json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n'
    def fn(k,*l):out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(l)+'\n'
    for tag in ('load','tick'):
        js(f'data/minecraft/tags/function/{tag}.json',dict(values=[f'{NS}:{tag}']))
    js('pack.mcmeta',dict(pack=dict(pack_format=48,description='ORIGINS | Private Iceglass Lens Operations')))
    js(f'data/{NS}/tags/block/passable.json',dict(values=['minecraft:air','minecraft:cave_air','minecraft:void_air']))
    fn('load',*(f'scoreboard objectives add {v} '+('trigger' if n=='use' else 'dummy') for n,v in OBJ.items()),
       f'scoreboard players set #private {obj("gate")} 0',
       f'scoreboard players reset * {obj("use")}')
    # Baked canonical Anvil has no Lab or sparse-installer counters.
    world_guard=f'if {matches("gate",1,"#private")} if score #armed owca_gate matches 1'
    geometry=[]
    for feet,support,target,type_ in POINTS.values():
        x,y,z=feet
        geometry.extend([
            f'execute unless loaded {xyz(feet)} run return 0',
            f'execute unless loaded {xyz(target)} run return 0',
            f'execute unless block {x} {y-1} {z} minecraft:{support} run return 0',
            f'execute unless block {xyz(feet)} #{NS}:passable run return 0',
            f'execute unless block {x} {y+1} {z} #{NS}:passable run return 0',
            f'execute unless block {xyz(target)} minecraft:{type_} run return 0'])
    fn('geometry/ready',*geometry,'return 1')
    fn('tick',
       f'scoreboard players remove @a[scores={{{obj("cooldown")}=1..}}] {obj("cooldown")} 1',
       f'scoreboard players remove @a[scores={{{obj("time")}=1..}}] {obj("time")} 1',
       f'execute as @a[scores={{{obj("stage")}=1,{obj("time")}=..0}}] run '+call('expire'),
       f'execute in minecraft:overworld positioned -1436 123 -1895 {world_guard} '
       f'if entity @a[gamemode=adventure,distance=..65,scores={{owz_realm=1,owz_entry_safe=..0,owzp_lv=6..10}}] '
       f'if function {NS}:geometry/ready '
       'as @a[gamemode=adventure,distance=..65,scores={owz_realm=1,owz_entry_safe=..0,owzp_lv=6..10}] at @s '
       'if dimension minecraft:overworld run '+call('eligible'),
       # Never queue a remote or off-gate action until its player later returns.
       f'scoreboard players reset @a[scores={{{obj("use")}=1..}}] {obj("use")}',
       f'scoreboard players reset @a[scores={{{obj("use")}=..-1}}] {obj("use")}')
    fn('expire',zero('stage'),zero('wread'),zero('eread'))
    eligible=[]
    cast_checks=[]
    for idx,(key,(feet,support,target,type_)) in enumerate(POINTS.items(),1):
        x,y,z=feet
        centre=(x+.5,y,z+.5)
        entry=(f'execute positioned {xyz(centre)} if entity @s[distance=..0.62] if loaded {xyz(target)} '
               f'if block {x} {y-1} {z} minecraft:{support} if block {xyz(feet)} #{NS}:passable '
               f'if block {x} {y+1} {z} #{NS}:passable if block {xyz(target)} minecraft:{type_} ')
        eligible.append(entry+'run '+call('stand/'+key))
        fn('stand/'+key,set_('site',idx),
           f'execute unless {matches("cooldown","1..")} run scoreboard players enable @s {obj("use")}',
           f'execute if {matches("use","1..3")} unless {matches("cooldown","1..")} at @s run '+call('try'))
        js(f'data/{NS}/predicate/hit/{key}.json',dict(condition='minecraft:location_check',
            predicate={'position':{a:{'min':v,'max':v+.999999} for a,v in zip('xyz',target)}}))
        cast_checks.append(f'execute if {matches("site",idx)} if predicate {NS}:hit/{key} '
                           f'if block ~ ~ ~ minecraft:{type_} run '+rr('inspect/'+key))
    fn('eligible',*eligible)
    fn('try',op('request','=','use'),f'scoreboard players reset @s {obj("use")}',
       set_('cooldown',COOLDOWN),set_('cast',STEPS),
       f'execute anchored eyes positioned ^ ^ ^ anchored feet store result score @s {obj("result")} run '+call('ray'),
       f'execute unless {matches("result",1)} run '+txt('Aim at the engraved block from its marked standing shelf and inspect again.'))
    fn('ray',*cast_checks,
       f'execute unless block ~ ~ ~ #{NS}:passable run return 0',
       f'execute unless {matches("cast","1..")} run return 0',
       f'scoreboard players remove @s {obj("cast")} 1',
       f'execute positioned ^ ^ ^{STEP:g} run '+rr('ray'))
    fn('inspect/ground',f'execute unless {matches("request",1)} run '+rr('help/ground'),
       f'execute if {matches("stage",1)} run '+rr('help/already'),
       set_('stage',1),set_('time',TIME),zero('wread'),zero('eread'),
       f'execute store result score @s {obj("west")} run random value 0..1',
       f'execute store result score @s {obj("east")} run random value 0..1',
       *messages('Observation started. Each lens reports a private reading; inspect both before returning to the rail.'))
    fn('help/ground',*messages('Grounding Shelf: /trigger owio_use set 1 to begin an observation.'))
    fn('help/already',*messages('An observation is already open. Inspect the other lens, or return once it expires.'))
    fn('help/missing',*messages('Start at the Grounding Shelf and inspect both physical lenses.'))
    fn('help/lens',*messages('Lens inspection uses /trigger owio_use set 1.'))
    for key,flag in (('west','wread'),('east','eread')):
        fn('inspect/'+key,f'execute unless {matches("request",1)} run '+rr('help/lens'),
           f'execute unless {matches("stage",1)} run '+rr('help/missing'),
           f'execute if {matches(flag,1)} run '+rr('read/'+key),
           set_(flag,1),rr('read/'+key))
        fn('read/'+key,*(f'execute if {matches(key,v)} run '+txt(f'{key.title()} Lens: reading {s}.') for v,s in ((0,'I'),(1,'II'))),'return 1')
    fn('inspect/rail',f'execute unless {matches("stage",1)} run '+rr('help/missing'),
       f'execute unless {matches("wread",1)} run '+rr('help/missing'),
       f'execute unless {matches("eread",1)} run '+rr('help/missing'),
       f'execute if {matches("request",1)} run '+rr('help/rail'),
       f'execute if {matches("request",2)} if {same("west","east")} run '+rr('aligned'),
       f'execute if {matches("request",3)} unless {same("west","east")} run '+rr('aligned'),
       *messages('That line does not match your readings. Reinspect if needed; both observations are retained.'))
    fn('help/rail',*messages('Same readings: Parallel (set 2). Different readings: Crossed (set 3). Keep aiming at the copper witness.'))
    fn('aligned',set_('stage',2),zero('time'),zero('wread'),zero('eread'),
       *messages('Iceglass Relay aligned. Use the dry return walk; no teleport needed.'))
    return out

@dataclass
class Attempt:
    """Executable behavioral model for solo conditions, not a fake server transcript."""
    stage:int=0
    time:int=0
    cooldown:int=0
    bits:tuple=(0,0)
    read:tuple=(False,False)

    def advance(self,n):
        self.time=max(0,self.time-n);self.cooldown=max(0,self.cooldown-n)
        if not self.time and self.stage==1:self.stage=0;self.read=(False,False)

    def act(self,where,request,*,look=True,enabled=True,bits=(0,0)):
        if not enabled or where not in POINTS or request not in (1,2,3) or self.cooldown:return 'inactive'
        self.cooldown=COOLDOWN
        if not look:return 'aim'
        if where=='ground':
            if request!=1 or self.stage==1:return 'ground'
            self.stage=1;self.time=TIME;self.bits=bits;self.read=(False,False);return 'begun'
        if self.stage!=1:return 'missing'
        if where in ('west','east'):
            if request!=1:return 'inspect'
            v=list(self.read);i=int(where=='east');v[i]=True;self.read=tuple(v)
            return f'read:{self.bits[i]}'
        if not all(self.read):return 'missing'
        if request==1:return 'recap'
        if (request==2)!=(self.bits[0]==self.bits[1]):return 'wrong'
        self.stage=2;self.time=0;self.read=(False,False)
        return 'aligned'

def test(files):
    f=lambda name:files[f'data/{NS}/function/{name}.mcfunction']
    assert len(OBJ.values())==len(set(OBJ.values())) and all(len(v)<=16 for v in OBJ.values())
    assert all(token not in ''.join(files.values()) for token in (' give ',' experience add ',' summon ',' setblock ',' tp '))
    assert '#armed owca_gate matches 1' in f('tick') and '#private owio_gate matches 1' in f('tick')
    assert 'owzs_stage' not in f('tick') and '#build owz_state' not in f('tick')
    assert 'geometry/ready' in f('tick') and f('geometry/ready').count('unless block')==16
    assert 'set #private owio_gate 0' in f('load') and 'reset * owio_use' in f('load')
    assert 'add #private owio_gate 0' not in f('load') and 'set #private owio_gate 1' not in f('load')
    assert 'owzp_lv=6..10' in f('tick') and 'owzc_level' not in f('tick') and 'owz_entry_safe=..0' in f('tick')
    assert f('ray').count('if predicate')==4 and f('ray').count('remove @s owio_cast 1')==1
    assert all(f'inspect/{k}' in f('ray') for k in POINTS)
    assert 'store result score @s owio_ok' in f('try') and 'anchored eyes' in f('try')
    assert '@s owio_wr matches 1' in f('inspect/rail') and '@s owio_er matches 1' in f('inspect/rail')
    matrix=[]
    for bits in ((0,0),(0,1),(1,0),(1,1)):
        a,b=Attempt(),Attempt()
        assert a.act('ground',1,enabled=False,bits=bits)=='inactive'
        assert a.act('ground',1,look=False,bits=bits)=='aim' and a.stage==0
        assert a.act('ground',1,bits=bits)=='inactive';a.advance(COOLDOWN)
        assert a.act('ground',1,bits=bits)=='begun';a.advance(COOLDOWN)
        assert a.act('east',1)==f'read:{bits[1]}';a.advance(COOLDOWN)
        assert a.act('east',1)==f'read:{bits[1]}' and a.read==(False,True);a.advance(COOLDOWN)
        assert a.act('rail',2)=='missing';a.advance(COOLDOWN)
        assert a.act('west',1)==f'read:{bits[0]}' and a.read==(True,True);a.advance(COOLDOWN)
        assert b.stage==0 and b.read==(False,False)
        expected=2 if bits[0]==bits[1] else 3
        assert a.act('rail',5-expected)=='wrong' and a.read==(True,True);a.advance(COOLDOWN)
        assert a.act('rail',expected)=='aligned';a.advance(COOLDOWN)
        assert a.act('rail',expected)=='missing'
        matrix.append(dict(readings=bits,choice=expected,solo_result='aligned',other_player_untouched=True))
    a=Attempt();assert a.act('ground',1)=='begun';a.advance(TIME)
    assert a.stage==0 and a.act('west',1)=='missing'
    return matrix

def build(geometry,proof,out):
    evidence=audit(geometry,proof);files=make_files()
    evidence['offline_behavior_matrix']=test(files)
    out.mkdir(parents=True,exist_ok=True)
    path=out/'ORIGINS-Iceglass-Observation-Private.zip'
    with ZipFile(path,'w') as z:
        for name,txt_ in sorted(files.items()):
            zi=ZipInfo(name,(2026,1,1,0,0,0))
            z.writestr(zi,txt_,ZIP_DEFLATED,compresslevel=9)
    with ZipFile(path) as z:assert not z.testzip()
    evidence['pack_sha256']=sha256(path.read_bytes()).hexdigest()
    (out/'Iceglass-Observation-Verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('geometry','proof','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();build(a.geometry,a.proof,a.out)
