"""Offset-bound, disabled-by-default Zapdos/Moltres harvesting extension."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from profession_node import claim_denial, claim_refresh, precision
from stillwing_economy import snbt_string

N='origins_realm_harvest'
O='owrh_'
PROFILES={
 'zapdos':dict(realm=2,host='fern',tool='shears',tool_name='Stormkeeper Shears',tool_cmd=423230,
               material='string',name='Stormfern Fiber',cmd=423231,respawn=500),
 'moltres':dict(realm=3,host='copper_ore',tool='wooden_pickaxe',tool_name='Ashford Pick',tool_cmd=423232,
                material='raw_copper',name='Blackglass Copper',cmd=423233,respawn=700),
}
AIR={'air','cave_air','short_grass','fern','dead_bush'}
NODE='@e[type=minecraft:interaction,tag=owrh.node,distance=..0.18,sort=nearest,limit=1]'

def base(mat):return mat.split('[',1)[0].removeprefix('minecraft:')
def geometry(data):
    layers={tuple(b[:3]):base(b[3]) for b in data['blocks']}
    def at(x,y,z):
        if not (0<=x<data['width'] and 0<=z<data['depth']):return 'void'
        if (x,y,z) in layers:return layers[x,y,z]
        h,m,w=data['terrain'][z][x]
        if y==h:return base(m)
        if y<h:return 'stone' if y>=data['base_y'] else 'void'
        return 'water' if w is not None and y<=w else 'air'
    return at

def dry_reachable(data, goals):
    at=geometry(data); spawn=tuple(data['spawn'])
    if len(spawn)==2:spawn=(spawn[0],data['spawn_y'],spawn[1])
    def standing(p):
        x,y,z=p
        return at(x,y-1,z) not in AIR|{'water','lava','void','lily_pad','spruce_fence','spruce_trapdoor'} and at(x,y,z) in AIR and at(x,y+1,z) in AIR
    if not standing(spawn):raise ValueError('District origin has no dry spawn stand')
    seen={spawn}; queue=deque([spawn]); goals=set(goals)
    while queue and goals-seen:
        x,y,z=queue.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in (y,y-1,y+1):
                t=(u,h,v)
                if t in seen or not standing(t):continue
                if h>y and at(x,y+2,z) not in AIR:continue
                if h<y and at(u,y+1,v) not in AIR:continue
                seen.add(t); queue.append(t)
    if goals-seen:raise ValueError(f'No dry path to {sorted(goals-seen)}')

def resolve(composition, local_sites, root):
    if composition['schema']!='origins.world-zero.compose.v1' or local_sites['schema']!='origins.realm-harvest.sites.v1':
        raise ValueError('Unknown composition or harvest-site schema')
    districts={d['id']:d for d in composition['districts']}
    seen=set(); occupied=set(); result=[]
    for source in local_sites['sites']:
        d=districts[source['district']]
        realm=d['realm']
        if realm in seen or realm not in PROFILES or d['status']!='preview':raise ValueError('Harvest binding requires distinct preview districts')
        seen.add(realm); profile=PROFILES[realm]
        name=Path(d['geometry'])
        if name.name!=str(name):raise ValueError('Composition geometry must be a local basename')
        raw=(root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=d['sha256']:raise ValueError('Composition geometry digest mismatch')
        g=json.loads(raw)
        if [g['width'],g['depth']]!=d['size']:raise ValueError('Composition bounds differ from source')
        at=geometry(g); ox,oz=d['origin']
        if type(ox) is not int or type(oz) is not int:raise ValueError('Origin must be integral')
        def point(seq):
            if len(seq)!=3 or any(type(v) is not int for v in seq):raise ValueError('Expected integral xyz')
            x,y,z=seq
            if not (0<=x<g['width'] and 0<=z<g['depth'] and -64<=y<=318):raise ValueError('Local point outside district')
            return x,y,z
        def translate(p):x,y,z=p;return (ox+x,y,oz+z)
        # Anchor must agree with an authored store site, not a free coordinate.
        service=g['sites'][source['service']]
        keeper=point(source['keeper'])
        if keeper!=(service['x'],service['feet_y'],service['z']):raise ValueError('Store does not match authored geometry')
        nodes=[]
        if not 1<=len(source['nodes'])<=12:raise ValueError('Choose one to twelve authored nodes')
        for entry in source['nodes']:
            block=point(entry['host']); foot=point(entry['feet'])
            if at(*block)!=profile['host']:raise ValueError(f'{realm} missing real {profile["host"]} at {block}')
            if abs(block[0]-foot[0])+abs(block[2]-foot[2])!=1 or foot[1]-block[1] not in (0,1):raise ValueError('Unworkable host face')
            if abs(foot[0]-keeper[0])+abs(foot[2]-keeper[2])<18:raise ValueError('Resource too close to protected service')
            b,f=translate(block),translate(foot)
            if b in occupied or f in occupied:raise ValueError('Overlapping translated harvest anchors')
            occupied.update((b,f)); nodes.append((b,f))
        dry_reachable(g,[keeper,*[tuple(entry["feet"]) for entry in source["nodes"]]])
        result.append((realm,translate(keeper),nodes))
    return result

def op(l,k,operator,r,j):return f'scoreboard players operation {l} {O+k} {operator} {r} {O+j}'
def setv(k,n,t='@s'):return f'scoreboard players set {t} {O+k} {n}'
def add(k,n,t='@s'):return f'scoreboard players add {t} {O+k} {n}'
def say(s):return 'tellraw @s '+json.dumps({'text':s})
def call(k):return f'function {N}:{k}'
def pos(a):return ' '.join(map(str,a))
def item(p,kind,q=None):
    n=p['realm']
    if kind=='tool':baseid,cmd,name,data=p['tool'],p['tool_cmd'],p['tool_name'],f'{{realm:{n},tier:1,tool:1b}}'
    else:baseid,cmd,name,data=p['material'],p['cmd'],p['name']+f' Q{q}',f'{{realm:{n},quality:{q},gather:1b}}'
    return f'minecraft:{baseid}[custom_model_data={cmd},custom_data={{origins_realm_harvest:{data}}},custom_name={snbt_string(json.dumps({"text":name},ensure_ascii=False))}]'

def build(sites=()):
    f={}
    def fn(k,*ls):f[k]='\n'.join(ls)+'\n'
    keys='id rank uses2 uses3 owner lock last due hits now delta q swing okay input'.split()
    fn('load',*[f'scoreboard objectives add {O+k} '+('trigger' if k=='input' else 'dummy') for k in keys],
       'scoreboard objectives add owrh_enabled dummy',add('id',0,'#next'),*[f'scoreboard players add #{name} owrh_enabled 0' for name in PROFILES])
    tick=[]
    for realm,store,nodes in sites:
        p=PROFILES[realm];r=p['realm']
        gate=f'if score #build owz_state matches 2 if score #{realm} owrh_enabled matches 1'
        tick.extend([
            f'execute in minecraft:overworld {gate} run '+call('install/'+realm),
            f'execute in minecraft:overworld {gate} as @e[type=interaction,tag=owrh.r{r}] at @s run '+call('node/'+realm),
            f'execute {gate} as @a[gamemode=adventure,scores={{owz_realm={r}}}] at @s if dimension minecraft:overworld run '+call('player/'+realm)])
        sx,sy,sz=store
        wear_init='execute if entity @s[tag=owrh.issued3] unless score @s owrh_uses3 matches 0..12 run '+setv('uses3',12)
        if r==2:
            wear_init='execute if score #zapdos owsr_gate matches 1 if entity @s[tag=owrh.issued2] unless score @s owrh_uses2 matches 0..12 run '+setv('uses2',12)
        fn('player/'+realm,'scoreboard players enable @s owrh_input',wear_init,
           'execute if score @s owrh_swing matches 1.. run scoreboard players remove @s owrh_swing 1',
           f'execute if entity @s[x={sx+.5},y={sy},z={sz+.5},distance=..3] if score @s owrh_input matches {r} run '+call('issue/'+realm),
           setv('input',0))
        fn('issue/'+realm,
           f'execute if entity @s[tag=owrh.issued{r}] run return run '+say('Your realm tool was already issued.'),
           f'execute unless function {N}:space run return run '+say('Make room for your realm tool.'),
           'execute store success score @s owrh_okay run give @s '+item(p,'tool')+' 1',
           'execute unless score @s owrh_okay matches 1 run return 0',
           f'execute unless score @s owrh_id matches 1.. run '+call('profile'),
           f'tag @s add owrh.issued{r}',*[setv('uses3',12)] if r==3 else [],say(f'{p["tool_name"]} issued for {realm.title()} only.'))
        install=[]
        validate=[]
        for index,(block,foot) in enumerate(nodes):
            x,y,z=foot; bx,_,bz=block
            center=(x+.5+.35*(bx-x),y,z+.5+.35*(bz-z))
            tag=f'owrh.r{r}_{index}';c=pos(center)
            validate.append(f'execute if entity @s[tag={tag}] if block {pos(block)} minecraft:{p["host"]} run return 1')
            install += [
              f'execute positioned {c} if loaded ~ ~ ~ if entity @a[distance=..22,gamemode=adventure,scores={{owz_realm={r}}}] if block {pos(block)} minecraft:{p["host"]} unless entity @e[type=interaction,tag={tag},distance=..0.18] run summon interaction ~ ~ ~ {{width:0.7f,height:1.3f,response:1b,Tags:["owrh.node","owrh.r{r}","{tag}"]}}',
              f'execute positioned {c} as @e[type=interaction,tag={tag},distance=..0.18] unless score @s owrh_due matches 0.. run '+call('reset')]
        fn('install/'+realm,*install)
        fn('validate/'+realm,*validate,'return 0')
        fn('node/'+realm,
           f'execute unless function {N}:validate/{realm} run return 0',
           'execute if score @s owrh_due matches 1.. if score @s owrh_due <= #global owrh_now run '+call('reset'),
           'execute if score @s owrh_owner matches 1.. if score @s owrh_lock <= #global owrh_now run '+call('release'),
           'execute if score #global owrh_delta matches 0 if score @s owrh_due matches 0 unless score @s owrh_owner matches 1.. run particle minecraft:happy_villager ~ ~0.4 ~ .15 .15 .15 0 1 normal @a[distance=..8]',
           'execute if score #global owrh_delta matches 0 if score @s owrh_due matches 1.. run particle minecraft:smoke ~ ~0.4 ~ .15 .15 .15 0 1 normal @a[distance=..8]',
           f'execute if data entity @s attack on attacker if entity @s[gamemode=adventure,distance=..4.5,tag=owrh.issued{r},scores={{owz_realm={r},owrh_rank=1..,owrh_swing=0}}] run '+call('hit/'+realm),
           'data remove entity @s attack',
           op('@s','delta','=','#global','now'),op('@s','delta','-=','@s','last'),
           'execute if score @s owrh_owner matches 1.. if score @s owrh_delta matches 7..13 run particle minecraft:crit ~ ~0.65 ~ .1 .14 .1 0 2 normal @a[distance=..7]')
        tool=f'minecraft:{p["tool"]}[custom_data~{{origins_realm_harvest:{{realm:{r},tier:1,tool:1b}}}}]'
        fn('hit/'+realm,
           f'execute unless items entity @s weapon.mainhand {tool} run return 0',
           *['execute unless score @s owrh_uses3 matches 1.. run return run '+say('The Ashford Pick needs a Cistern Fitting.')] if r==3 else [
               'execute if score #zapdos owsr_gate matches 1 unless score @s owrh_uses2 matches 1.. run return run '+say('Bring a Stormfern Wrap to Tollreed Exchange.')],
           'execute unless score @s owrh_id matches 1.. run return 0',
           f'execute if score {NODE} owrh_due matches 1.. run return 0',
           claim_denial(NODE,O,say('This shared patch has a current claimant.')),
           f'execute if score {NODE} owrh_hits matches 2 unless function {N}:space run return run '+say('Make room before harvesting.'),
           *claim_refresh(NODE,op,add,100),setv('swing',6),*precision(NODE,O,op,add),add('hits',1,NODE),
           *['scoreboard players remove @s owrh_uses3 1'] if r==3 else [
               'execute if score #zapdos owsr_gate matches 1 run scoreboard players remove @s owrh_uses2 1'],
           f'execute if score {NODE} owrh_hits matches 3 run '+call('give/'+realm))
        fn('give/'+realm,
           *[f'execute if score {NODE} owrh_q matches {q} run give @s {item(p,"material",q)} 1' for q in (1,2,3)],
           op(NODE,'due','=','#global','now'),add('due',p['respawn'],NODE),f'execute as {NODE} run '+call('release'))
    fn('tick','execute store result score #global owrh_now run time query gametime',
       op('#global','delta','=','#global','now'),setv('now',10,'#step'),op('#global','delta','%=','#step','now'),*tick) if tick else fn('tick','return 0')
    fn('profile',add('id',1,'#next'),op('@s','id','=','#next','id'),setv('rank',1),setv('swing',0))
    fn('release',*[setv(k,v) for k,v in [('owner',0),('lock',0),('hits',0),('last',0),('q',1)]])
    fn('reset',setv('due',0),call('release'))
    fn('space',setv('okay',0),*[f'execute unless items entity @s {k}.{i} * run '+setv('okay',1)
        for k,c in [('inventory',27),('hotbar',9)] for i in range(c)],'return run scoreboard players get @s owrh_okay')
    return f

def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--composition',type=Path)
    p.add_argument('--sites',type=Path)
    a=p.parse_args()
    if bool(a.composition)!=bool(a.sites):p.error('Supply both the composition and authored sites or neither (dormant).')
    sites=resolve(json.loads(a.composition.read_text()),json.loads(a.sites.read_text()),a.composition.parent) if a.composition else []
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        def write(name,data):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Realm Harvest Candidate, initially disabled'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[N+':'+tag]}))
        for k,v in sorted(build(sites).items()):write(f'data/{N}/function/{k}.mcfunction',v)

if __name__=='__main__':main()
