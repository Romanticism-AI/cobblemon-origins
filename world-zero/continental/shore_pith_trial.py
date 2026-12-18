"""Private authored shore plants and one Cook order; not a Fishing provider."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from audit_frostpine_meltwater import (audit,BOWL,STANCES,AIR,decode_archive,vox_walk,
    BEDS,COMMON,LOOPS,PROFILE,TIMBER,trace,world)
from canonical_arrival import REALMS,inputs
import profession_chains as recipes
import sparse_world

NS='origins_private_shore_pith'
SHORE='owxsh_gate'
COOK='owxsh_cook'
REQUEST='owxsh_order'
COOLDOWN=600
LEASE=80
NODES=(('west',STANCES[0],(-1289,105,-442)),('south',STANCES[1],(-1286,105,-440)))
SLOTS=tuple(f'{k}.{i}' for k,n in [('hotbar',9),('inventory',27)] for i in range(n))
PITH='minecraft:wheat[custom_data={origins_seed:{key:"river_pith",quality:1}}]'
STOCK='minecraft:wheat[custom_data={origins_seed:{key:"river_pith",quality:1}},!minecraft:custom_model_data]'


def pos(p):return ' '.join(map(str,p))
def up(p,h=1):return (p[0],p[1]+h,p[2])


def bind(root,rehearsal):
    hunts=root/'hunts'
    proof=audit(hunts,rehearsal)
    mask=decompress((root/'continent/Continental-Masks.json.gz').read_bytes())
    job=json.loads((hunts/'Frostpine-Hollow-Sparse-Job.json').read_bytes())
    if sha256(mask).hexdigest()!=job['mask_sha256']:
        raise ValueError('Wrong exact Articuno mask')
    terrain=sparse_world.parse_masks(sparse_world.strict(mask))['articuno']
    v={(c['cx']*16+x,y,c['cz']*16+z):m.removeprefix('minecraft:')
       for c in job['chunks'] for x,z,low,high,m in c['columns'] for y in range(low,high+1)}
    report=json.loads((hunts/'Frostpine-Hollow-Proof.json').read_text())
    mouth,rear=tuple(report['mouth']),tuple(report['rear'])
    protected=set(map(world,[*BEDS,COMMON,*[p for pair in TIMBER for p in pair]]))
    trails={world((x,PROFILE[z][3]+1,z)) for loop in LOOPS for x,z in trace(loop)}
    wet=v|{k:'water' for k in BOWL}
    planted=wet.copy()
    with ZipFile(rehearsal) as z:
        read=decode_archive(z)
        for k,stance,bed in NODES:
            x,y,t=bed
            rows=terrain.get((x//16,t//16))
            if (rows is None or not rows[t%16]&(1<<(x%16))
                or any((p[0],p[2])==(x,t) for p in protected|trails|set(STANCES))
                or sum(abs(a-b) for a,b in zip(stance,bed))!=1
                or not any(abs(a-x)+abs(c-t)==1 for a,_,c in BOWL)
                or read(up(bed,-1))!='minecraft:tuff'
                or any(read(up(bed,i))!=AIR for i in (0,1,2))):
                raise ValueError('Bed is not a separate exact dry-shore planting witness')
            planted[bed]='moss_block'
            planted[up(bed)]='fern'
    before,after,back=vox_walk(wet,mouth),vox_walk(planted,mouth),vox_walk(planted,rear)
    if any(k not in after or k not in back or before[k]!=after[k]
           for k in trails|set(STANCES)|{mouth,rear}):
        raise ValueError('Planted beds interfere with preexisting circulation')
    court=inputs(root/'landmarks',root/'neutral')[0]['articuno']
    return {'wet':proof['proposal'],'source':proof['reviewed'],'bank_steps':[after[p] for p in STANCES],
            'rear_steps':[after[rear],back[mouth]],'court':court,'authority':'private proposed plant, not fishing'}


def build(site):
    data=recipes.compile_graph(json.loads(recipes.BASE.read_text()))
    rec=next(r for r in data['recipes'] if r['id']=='meltwater_cake')
    stock=data['items']['river_pith']; out=data['items']['meltwater_cake']
    if (rec['inputs']!={'river_pith':2} or rec['requires']!='observed_fishing'
        or stock['base']!='wheat' or stock['external']!='origins_seed:{key:"river_pith",quality:%q}'
        or out['cmd']!=423245 or out['base']!='bread'):
        raise ValueError('Approved Cook order or exact stock identity changed')
    cake=recipes.result(data,'meltwater_cake',1)
    cake_pred=recipes.pred(data,'meltwater_cake',1)[:-1]+',custom_model_data=423245]'
    f={}
    def put(k,*lines):f[k]='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def need(cond):return f'execute unless {cond} run return 0'
    def setv(k,v,a='@s'):return f'scoreboard players set {a} owxsh_{k} {v}'
    def op(a,k,b,j):return f'scoreboard players operation {a} owxsh_{k} = {b} owxsh_{j}'
    def say(t):return 'tellraw @s '+json.dumps({'text':t})
    keys='gate cook owner due until next now slot ok paid count observed seen age'.split()
    marker_clear='execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxsh.plant]'
    put('load',*(f'scoreboard objectives add owxsh_{x} dummy' for x in keys),
        f'scoreboard objectives add {REQUEST} trigger',setv('gate',0,'#armed'),setv('cook',0,'#armed'),
        f'scoreboard players reset * {REQUEST}','scoreboard players reset * owxsh_seen',marker_clear,
        *(call('release/'+k) for k,_,_ in NODES))
    place={p:m for _,_,bed in NODES for p,m in ((bed,'moss_block'),(up(bed),'fern'))}
    wet=site['wet']
    if set(map(tuple,wet['tuff_cells_to_replace_in_a_separate_approved_hydrology_pass']))!=BOWL:
        raise ValueError('Unexpected wet fixture')
    cells={}
    for k,m in (('stone_floor_keep','stone'),('same_height_tuff_rim_keep','tuff')):
        cells.update({tuple(p):m for p in wet[k]})
    for p in BOWL:cells[p]='water[level=0]'
    air={up(p,h) for p in BOWL|set(map(tuple,wet['same_height_tuff_rim_keep'])) for h in (1,2)}-set(place)
    for p in STANCES:air.update((p,up(p),up(p,2)))
    watch=[need('dimension minecraft:overworld')]
    watch.extend(need('loaded '+pos(p)) for p in sorted(set(cells)|air|set(place)))
    watch.extend(need('block '+pos(p)+' minecraft:'+m) for p,m in sorted(cells.items()))
    watch.extend(need('block '+pos(p)+' minecraft:air') for p in sorted(air))
    put('wet',*watch,'return 1')
    put('plants',need(call('wet')),*(need(f'block {pos(p)} minecraft:{m}') for p,m in place.items()),'return 1')
    put('operator/place_plants','execute if entity @a run return 0',need(f'score #armed {SHORE} matches 0'),need(call('wet')),
        *(f'execute unless block {pos(p)} minecraft:air unless block {pos(p)} minecraft:{m} run return 0' for p,m in place.items()),
        *(f'execute positioned {pos(p)} if entity @e[dx=0,dy=0,dz=0] run return 0' for p in place),
        *(f'execute if block {pos(p)} minecraft:air run setblock {pos(p)} minecraft:{m} keep' for p,m in place.items()),
        'return run '+call('plants'))
    deps=[need(f'score #armed {o} matches 1') for o in ('owca_gate','owpa_gate')]
    put('operator/arm_shore',*deps,need(call('plants')),setv('gate',1,'#armed'),'return 1')
    put('operator/disarm_shore',setv('gate',0,'#armed'),marker_clear,*(call('release/'+k) for k,_,_ in NODES),'return 1')
    put('operator/arm_cook',*deps,need(f'score #armed {SHORE} matches 1'),setv('cook',1,'#armed'),'return 1')
    put('operator/disarm_cook',setv('cook',0,'#armed'),f'scoreboard players reset * {REQUEST}','return 1')
    put('profile',*deps,need('dimension minecraft:overworld'),
        need('entity @s[type=minecraft:player,gamemode=adventure,tag=owze.issued,tag=owxt.issued,nbt={DeathTime:0s}]'),
        need('score @s owz_realm matches 1'),need('score @s owze_id matches 1..'),
        need('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    tick=['execute store result score #clock owxsh_now run time query gametime']
    tick.extend(f'execute unless score #armed {o} matches 1 in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxsh.plant]'
        for o in (SHORE,'owca_gate','owpa_gate'))
    for k,stance,bed in NODES:
        x,y,z=stance
        loc=(x+.5+.31*(bed[0]-x),y,z+.5+.31*(bed[2]-z))
        prefix=f'execute in minecraft:overworld positioned {pos(loc)} if score #armed {SHORE} matches 1'
        marker=f'@e[type=minecraft:interaction,tag=owxsh.{k},distance=..0.20,sort=nearest,limit=1]'
        eligible='@a[gamemode=adventure,tag=owze.issued,distance=..12,scores={owz_realm=1}]'
        near=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.79]'
        holder='#'+k
        tick.extend((f'{prefix} unless {call("plants")} run kill {marker}',
                     f'{prefix} if {call("plants")} if entity {eligible} unless entity {marker} run summon minecraft:interaction ~ ~ ~ '
                     f'{{width:.55f,height:1.2f,response:1b,Tags:["owxsh.plant","owxsh.{k}"]}}',
                     f'{prefix} if {call("plants")} as {marker} run {call("node/"+k)}'))
        put('release/'+k,setv('owner',0,holder),setv('until',0,holder),setv('next',0,holder))
        put('node/'+k,
            f'execute unless score {holder} owxsh_due matches 0.. run '+setv('due',0,holder),
            f'execute if score {holder} owxsh_owner matches 1.. if score {holder} owxsh_until <= #clock owxsh_now run '+call('release/'+k),
            f'execute if score {holder} owxsh_due matches 1.. if score {holder} owxsh_due <= #clock owxsh_now run '+setv('due',0,holder),
            f'execute if data entity @s attack on attacker if {call("profile")} if {near} unless items entity @s weapon.mainhand * run '+call('hit/'+k),
            f'execute if data entity @s attack on attacker if {call("profile")} if {near} if items entity @s weapon.mainhand '
            'minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}] run '+call('hit/'+k),
            'execute if data entity @s attack run data remove entity @s attack')
        put('hit/'+k,need(f'score #armed {SHORE} matches 1'),need(call('profile')),need(near),need(call('plants')),
            f'execute if score {holder} owxsh_due matches 1.. run return run '+say('This shared pith bed is regrowing. Nothing collected.'),
            f'execute if score {holder} owxsh_owner matches 1.. unless score {holder} owxsh_owner = @s owze_id run return run '+say('Another worker is gathering this bed.'),
            f'execute if score {holder} owxsh_owner = @s owze_id if score {holder} owxsh_next <= #clock owxsh_now run return run '+call('harvest/'+k),
            f'execute if score {holder} owxsh_owner matches 1.. run return 0',
            f'scoreboard players operation {holder} owxsh_owner = @s owze_id',op(holder,'until','#clock','now'),
            f'scoreboard players add {holder} owxsh_until {LEASE}',op(holder,'next','#clock','now'),
            f'scoreboard players add {holder} owxsh_next 6',say('Stem reserved. Work the same pith bed again.'))
        put('harvest/'+k,need(f'score {holder} owxsh_owner = @s owze_id'),need(f'score {holder} owxsh_due matches 0'),
            setv('ok',0),*(f'execute if score @s owxsh_ok matches 0 unless items entity @s {slot} * '
                f'store success score @s owxsh_ok run item replace entity @s {slot} with {PITH} 1' for slot in SLOTS),
            'execute unless score @s owxsh_ok matches 1 run return run '+say('Clear one main inventory slot. The bed was not depleted.'),
            op(holder,'due','#clock','now'),f'scoreboard players add {holder} owxsh_due {COOLDOWN}',
            'scoreboard players operation @s owxsh_observed = @s owze_id',call('release/'+k),
            say('Collected one River Pith Q1. This bed is regrowing.'))
    x,y,z=REALMS['articuno'][4]
    if tuple(site['court']['anchor'])!=(x,y,z) or len(site['court']['pad'])!=9:
        raise ValueError('Cook court proof differs')
    put('cook/eligible',need(f'score #armed {COOK} matches 1'),need(f'score #armed {SHORE} matches 1'),need(call('profile')),
        need('score @s owxsh_observed = @s owze_id'),
        need(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..1.25]'),
        need('function origins_canonical_arrival:pad/articuno'),'return 1')
    tick.append(f'execute if score #armed {COOK} matches 1 as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if {call("cook/eligible")} run '+call('cook/desk'))
    tick.extend(f'scoreboard players reset @a[scores={{{REQUEST}={s}}}] {REQUEST}' for s in ('1..','..-1'))
    put('cook/desk',f'execute if score @s {REQUEST} matches 1 if score @s owxsh_seen matches 0.. run '+call('cook/fresh'),
        op('@s','seen','#clock','now'),f'scoreboard players enable @s {REQUEST}',
        'execute unless entity @s[tag=owxsh.intro] run '+say('Private Cook trial: /trigger owxsh_order. Two authentic River Pith Q1 make one Meltwater Trail Cake Q1.'),
        'tag @s add owxsh.intro')
    put('cook/fresh',op('@s','age','#clock','now'),'scoreboard players operation @s owxsh_age -= @s owxsh_seen',
        need('score @s owxsh_age matches 0..1'),'return run '+call('cook/order'))
    put('cook/order',need(call('cook/eligible')),need(f'score @s {REQUEST} matches 1'),setv('count',0),
        f'execute store result score @s owxsh_count run clear @s {STOCK} 0',
        'execute unless score @s owxsh_count matches 2.. run return run '+say('Need two authentic River Pith Q1.'),
        setv('slot',0),
        *(f'execute if score @s owxsh_slot matches 0 unless items entity @s {slot} * run '+call(f'cook/place/{i}')
          for i,slot in enumerate(SLOTS,1)),
        'execute unless score @s owxsh_slot matches 1..36 run return run '+say('Clear one main inventory slot. No Pith spent.'),
        setv('paid',0),f'execute store result score @s owxsh_paid run clear @s {STOCK} 2',
        'execute unless score @s owxsh_paid matches 2 run return run '+call('cook/rollback'),
        say('Meltwater Trail Cake Q1 crafted. Two River Pith spent.'))
    rollback=[]
    for i,slot in enumerate(SLOTS,1):
        put(f'cook/place/{i}',setv('ok',0),
            f'execute unless items entity @s {slot} * store success score @s owxsh_ok run item replace entity @s {slot} with {cake} 1',
            f'execute if score @s owxsh_ok matches 1 run '+setv('slot',i))
        rollback.append(f'execute if score @s owxsh_slot matches {i} run '+call(f'cook/rollback/{i}'))
        put(f'cook/rollback/{i}',need(f'items entity @s {slot} {cake_pred}'),
            f'execute if score @s owxsh_paid matches 1 run return run item replace entity @s {slot} with {PITH} 1',
            f'item replace entity @s {slot} with minecraft:air')
    put('cook/rollback',*rollback,say('Craft withheld; exact ingredient debit did not complete.'))
    put('tick',*tick)
    return f


def emit(site):
    with BytesIO() as stream:
        with ZipFile(stream,'w') as z:
            def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
            write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Proposed private shore plant and Cook order, OFF'}}))
            for k in ('load','tick'):
                write(f'data/minecraft/tags/function/{k}.json',json.dumps({'values':[NS+':'+k]}))
            for k,v in sorted(build(site).items()):write(f'data/{NS}/function/{k}.mcfunction',v)
            write('origins-shore-pith-proof.json',json.dumps(site,sort_keys=True))
        return stream.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('evidence',type=Path)
    p.add_argument('rehearsal',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    data=emit(bind(a.evidence,a.rehearsal))
    with a.out.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
