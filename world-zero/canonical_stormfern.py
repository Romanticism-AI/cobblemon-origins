"""Exact Rushwater Stormfern sources and Stormlee repeat service (private, OFF)."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from harvest_feedback import actionbar, countdown
from canonical_arrival import inputs
from canonical_frostpine import walk
from canonical_tool_issue import SLOTS
from profession_chains import CONSUME_ONE
from realm_harvest import PROFILES, item
from sparse_world import bounded_read, parse_masks, parse_job, strict
from starter_work_orders import SCOPE

NS='origins_canonical_stormfern'
O='owxsf_'
TRIGGER=O+'service'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
JOB='cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8'
HUNT=(934,70,573)
# Previously authored and independently checked in 806d7fce; not a scan of arbitrary ferns.
ANCHORS=(('shelf',(923,70,567),(923,70,568)),
         ('clay',(929,71,580),(928,71,580)),
         ('bank',(943,71,570),(944,71,570)))
GROUND={'tuff','clay','andesite','polished_tuff'}
DEPS=('owca_gate','owpa_gate','owxt_gate')
TOOL='minecraft:shears[custom_model_data=423230,custom_data~{origins_realm_harvest:{realm:2,tier:1,tool:1b}}]'
def wrap(grade):
    return 'minecraft:paper[custom_model_data=423241,custom_data~{origins_craft:{key:"stormfern_wrap",quality:%d}}]' % grade
LEASE=100


def at(p,dy):
    return p[0],p[1]+dy,p[2]


def pos(p):
    return ' '.join(map(str,p))


def bind(root):
    raw=bounded_read(root/'continent/Continental-Masks.json.gz')
    job=bounded_read(root/'hunts/Rushwater-Flats-Sparse-Job.json')
    if (sha256(raw).hexdigest(),sha256(job).hexdigest())!=(MASK,JOB):
        raise ValueError('Expected exact reviewed Rushwater job and continental ownership mask')
    ident,chunks=parse_job(strict(job),MASK,parse_masks(strict(raw)))
    if ident!='rushwater_flats' or any(c.realm!='zapdos' for c in chunks):
        raise ValueError('Only the exact Zapdos botanical job may be bound')
    blocks={(c.cx*16+x,y,c.cz*16+z):b.removeprefix('minecraft:')
            for c in chunks for (x,y,z),b in c.cells.items()}
    visited=walk(blocks,HUNT)
    seen=set()
    nodes=[]
    for key,host,feet in ANCHORS:
        checks={host,at(host,-1),at(host,1),feet,at(feet,1)}
        soil=blocks.get(at(host,-2));floor=blocks.get(at(feet,-1))
        if (checks&seen or checks&blocks.keys() or soil not in GROUND or floor not in GROUND
                or feet not in visited or HUNT not in walk(blocks,feet)
                or host[1]!=feet[1] or abs(host[0]-feet[0])+abs(host[2]-feet[2])!=1):
            raise ValueError('Approved Stormfern host no longer has unique clearance and a reciprocal dry work face')
        seen.update(checks)
        nodes.append(dict(id=key,host=host,feet=feet,soil=soil,floor=floor,steps=visited[feet]))
    courts,_=inputs(root/'landmarks',root/'neutral')
    return nodes,courts['zapdos']


def build(nodes=(),court=None):
    p=PROFILES['zapdos']
    if (p['realm'],p['host'],p['tool_cmd'],p['material'],p['cmd'],p['respawn'])!=(2,'fern',423230,'string',423231,500):
        raise ValueError('Unexpected change in approved Zapdos profile')
    wear,gain=SCOPE['zapdos'][-2:]
    if (wear,gain)!=('owrh_uses2',8):
        raise ValueError('Unexpected change in established Stormkeeper maintenance')
    if bool(nodes)!=bool(court):
        raise ValueError('Both the exact Rushwater nodes and Stormlee court are required')
    f={}
    def put(k,*lines):f[k]='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def need(c):return f'execute unless {c} run return 0'
    def say(s):return 'tellraw @s '+json.dumps({'text':s})
    def setv(k,v,a='@s'):return f'scoreboard players set {a} {O+k} {v}'
    def add(k,v,a='@s'):return f'scoreboard players add {a} {O+k} {v}'
    def op(a,k,sign,b,j):return f'scoreboard players operation {a} {O+k} {sign} {b} {O+j}'
    put('load',*(f'scoreboard objectives add {O+k} dummy' for k in
                 ('gate','time','phase','owner','last','until','ready','hits','quality','next','delta','result','wait')),
        f'scoreboard objectives add {TRIGGER} trigger',setv('gate',0,'#armed'),
        f'scoreboard players reset * {TRIGGER}',*((setv('wait',20,'#twenty'),) if nodes else ()))
    if not nodes:
        put('tick','return 0')
        return f
    defs=tuple(need(f'score #armed {g} matches 1') for g in DEPS)
    gate=(*defs,need(f'score #armed {O}gate matches 1'))
    overworld=need('dimension minecraft:overworld')
    clean='execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxsf.node]'
    put('operator/arm',*defs,setv('gate',1,'#armed'),'return 1')
    put('operator/disarm',setv('gate',0,'#armed'),f'scoreboard players reset * {TRIGGER}',clean,'return 1')
    remove_off=[f'execute in minecraft:overworld unless score #armed {g} matches 1 run kill @e[type=minecraft:interaction,tag=owxsf.node]'
                for g in (*DEPS,O+'gate')]
    real_player='@s[type=minecraft:player,tag=owrh.issued2,tag=owxt.issued,gamemode=adventure,nbt={DeathTime:0s},scores={owz_realm=2,owrh_id=1..,owrh_rank=1..}]'
    put('eligible',overworld,need(f'entity {real_player}'),
        need('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    tick=[*remove_off,*gate,f'execute store result score #now {O}time run time query gametime',
          op('#now','phase','=','#now','time'),setv('time',10,'#ten'),op('#now','phase','%=','#ten','time')]
    permits=[];writes=[];check=[]
    for site in nodes:
        key=site['id']; host=site['host']; feet=site['feet']
        x,y,z=host; a,b,c=feet
        h=pos(host); ft=pos(feet); soil=pos(at(host,-2)); bucket=pos(at(host,-1))
        hhead=pos(at(host,1)); fhead=pos(at(feet,1)); floor=pos(at(feet,-1))
        tag='owxsf.'+key
        center=f'{a+.5+.33*(x-a):g} {b:g} {c+.5+.33*(z-c):g}'
        selector=f'@e[type=minecraft:interaction,tag={tag},distance=..0.16,sort=nearest,limit=1]'
        near=f'@s[x={a+.5},y={b},z={c+.5},distance=..0.79]'
        n='#sf_'+key
        shape=(need(f'loaded {h}'),need(f'loaded {ft}'),need(f'block {soil} minecraft:{site["soil"]}'),
               need(f'block {floor} minecraft:{site["floor"]}'),need(f'block {ft} minecraft:air'),
               need(f'block {fhead} minecraft:air'),need(f'block {hhead} minecraft:air'))
        put('shape/'+key,overworld,*shape,need(f'block {bucket} minecraft:dirt'),need(f'block {h} minecraft:fern'),'return 1')
        permits.extend((*shape,
            f'execute unless block {bucket} minecraft:dirt unless block {bucket} minecraft:air run return 0',
            f'execute unless block {h} minecraft:fern unless block {h} minecraft:air run return 0',
            f'execute if block {h} minecraft:fern unless block {bucket} minecraft:dirt run return 0'))
        writes.extend((f'execute if block {bucket} minecraft:air run setblock {bucket} minecraft:dirt keep',
                       f'execute if block {bucket} minecraft:dirt if block {h} minecraft:air run setblock {h} minecraft:fern keep'))
        check.append(need(call('shape/'+key)))
        tick.extend((
            f'execute in minecraft:overworld positioned {center} unless function {NS}:shape/{key} run kill {selector}',
            f'execute in minecraft:overworld positioned {center} if function {NS}:shape/{key} if entity @a[gamemode=adventure,tag=owrh.issued2,distance=..14,scores={{owz_realm=2}}] unless entity {selector} run summon minecraft:interaction ~ ~ ~ {{width:.55f,height:1.25f,response:1b,Tags:["owxsf.node","{tag}"]}}',
            f'execute in minecraft:overworld positioned {center} if function {NS}:shape/{key} as {selector} run '+call('node/'+key)))
        put('node/'+key,add('owner',0,n),add('ready',0,n),
            f'execute if score {n} {O}ready matches 1.. if score {n} {O}ready <= #now {O}time run '+setv('ready',0,n),
            f'execute if score {n} {O}owner matches 1.. if score {n} {O}until <= #now {O}time run '+call('release/'+key),
            f'execute if score #now {O}phase matches 0 if score {n} {O}ready matches 0 unless score {n} {O}owner matches 1.. run particle minecraft:happy_villager ~ ~0.4 ~ 0.10 0.10 0.10 0 1 normal @a[distance=..10]',
            f'execute if score #now {O}phase matches 0 if score {n} {O}ready matches 1.. run particle minecraft:smoke ~ ~0.3 ~ 0.08 0.08 0.08 0 1 normal @a[distance=..10]',
            op(n,'delta','=','#now','time'),op(n,'delta','-=',n,'last'),
            f'execute if score {n} {O}owner matches 1.. if score {n} {O}delta matches 8..14 run particle minecraft:crit ~ ~0.6 ~ 0.07 0.08 0.07 0 1 normal @a[distance=..7]',
            f'execute if data entity @s attack on attacker if entity {near} if function {NS}:eligible if items entity @s weapon.mainhand {TOOL} run '+call('hit/'+key),
            'execute if data entity @s attack run data remove entity @s attack')
        put('release/'+key,*(setv(k,v,n) for k,v in (('owner',0),('until',0),('hits',0),('quality',1),('last',0))))
        put('recovering/'+key,*countdown(O,n,O+'ready','#now',O+'time','Stormfern patch · ready in '))
        put('claimed/'+key,*countdown(O,n,O+'until','#now',O+'time','Claimed by another worker · releases in '))
        put('hit/'+key,f'execute if score {n} {O}ready matches 1.. run return run '+call('recovering/'+key),
            f'execute if score {n} {O}owner matches 1.. unless score {n} {O}owner = @s owrh_id run return run '+call('claimed/'+key),
            f'execute unless score @s {wear} matches 1..12 run return run '+say('Your shears need a Stormfern Wrap at Stormlee.'),
            f'execute if score @s {O}next > #now {O}time run return 0',
            f'execute if score {n} {O}hits matches 2 run return run '+call('finish/'+key),
            f'execute if score {n} {O}owner matches 0 run '+call('release/'+key),
            f'scoreboard players operation {n} {O}owner = @s owrh_id',
            op(n,'until','=','#now','time'),add('until',LEASE,n),
            f'execute if score {n} {O}hits matches 1 if score {n} {O}delta matches 8..14 run '+add('quality',1,n),
            op(n,'last','=','#now','time'),add('hits',1,n),call('wear'),
            actionbar('Work the node again when the sparks appear. Three hits harvest; the sparks mark the quality window.'))
        put('finish/'+key,need(f'score {n} {O}owner = @s owrh_id'),
            op('@s','quality','=',n,'quality'),
            f'execute if score {n} {O}delta matches 8..14 run '+add('quality',1),setv('result',0),
            *(f'execute if score @s {O}quality matches {q} run '+call('deliver/'+str(q)) for q in (1,2,3)),
            f'execute unless score @s {O}result matches 1 run return run '+say('Free one slot; no final cut or wear was spent.'),
            op(n,'ready','=','#now','time'),add('ready',p['respawn'],n),call('release/'+key),
            call('wear'),say('Stormfern Fiber clipped. The host stays rooted; bring fiber to Stormlee.'))
    put('wear',f'scoreboard players remove @s {wear} 1',op('@s','next','=','#now','time'),add('next',6))
    for q in (1,2,3):
        put('deliver/'+str(q),*(f'execute if score @s {O}result matches 0 unless items entity @s {slot} * '
             f'store success score @s {O}result run item replace entity @s {slot} with {item(p,"material",q)} 1'
             for slot in SLOTS))
    # Operator-only, all coordinates must pass before any write. Pack never plants on load or tick.
    no_players='execute if entity @a run return 0'
    put('operator/plant',no_players,*defs,need(f'score #armed {O}gate matches 0'),
        'execute in minecraft:overworld run return run '+call('plant/overworld'))
    put('plant/overworld',no_players,overworld,*defs,need(f'score #armed {O}gate matches 0'),*permits,*writes,*check,'return 1')

    if court['code']!=2 or tuple(court['anchor'])!=(672,79,290) or len(court['pad'])!=9:
        raise ValueError('Wrong binding for Stormlee repeat service')
    x,y,z=court['anchor']
    put('court',*gate,need(call('eligible')),need(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..1.25]'),
        need('function origins_canonical_arrival:pad/zapdos'),'return 1')
    put('service/player',f'execute if score @s {TRIGGER} matches 1 run '+call('service/apply'),
        f'execute if score @s {TRIGGER} matches ..-1 run scoreboard players set @s {TRIGGER} 0',
        f'execute if score @s {TRIGGER} matches 1.. run scoreboard players set @s {TRIGGER} 0',
        f'execute if function {NS}:court run '+call('service/prompt'))
    first_service=(need('score #zapdos owxw_gate matches 1'),need('score @s owxw_r2 matches 4'))
    put('service/prompt',*first_service,
        f'scoreboard players enable @s {TRIGGER}',
        'execute unless entity @s[tag=owxsf.intro] run '+say('Stormkeeper service: offhand a Stormfern Wrap (Q1/Q2/Q3 restore 8/10/12 uses). /trigger '+TRIGGER),
        'tag @s add owxsf.intro')

    # Each tier applies its entire value or consumes nothing. No partial
    # restore, silent cap, or substitution for the first Q1 contract.
    service_guards=(need(call('court')),*first_service,
                    f'execute unless items entity @s weapon.mainhand {TOOL} run return run '+say('Hold your issued Stormkeeper Shears.'))
    put('service/apply',*service_guards,
        *(f'execute if items entity @s weapon.offhand {wrap(q)} run return run '+call(f'service/grade/{q}') for q in (1,2,3)),
        say('Hold one genuine Stormfern Wrap (Q1–Q3) in your offhand.'))
    for q in (1,2,3):
        restore=min(12,gain+2*(q-1))
        put(f'service/grade/{q}',*service_guards,
            need(f'items entity @s weapon.offhand {wrap(q)}'),
            f'execute unless score @s {wear} matches 0..{12-restore} run return run '+say(f'Wait until at least {restore} uses are worn. No wrap spent.'),
            setv('result',0),f'execute store success score @s {O}result run item modify entity @s weapon.offhand {NS}:consume_one',
            need(f'score @s {O}result matches 1'),f'scoreboard players add @s {wear} {restore}',
            say(f'Stormkeeper Shears serviced: +{restore} uses. One Q{q} wrap spent.'))
    tick.append('execute as @a at @s run '+call('service/player'))
    put('tick',*tick)
    return f


def write(output,sites=(),court=None):
    with ZipFile(output,'x') as z:
        def emit(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        emit('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS canonical Stormfern and Stormkeeper service (OFF)'}}))
        for event in ('load','tick'):
            emit(f'data/minecraft/tags/function/{event}.json',json.dumps({'values':[NS+':'+event]}))
        for k,v in sorted(build(sites,court).items()):
            emit(f'data/{NS}/function/{k}.mcfunction',v)
        if sites:
            emit(f'data/{NS}/item_modifier/consume_one.json',json.dumps(CONSUME_ONE))
            emit('origins-canonical-stormfern-proof.json',json.dumps({'nodes':sites,'court':court,'mask':MASK,'rushwater':JOB,
                 'starts_off':True,'automatic_placement':False,'client_verified':False,'server_launched':False},sort_keys=True))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--evidence-root',type=Path)
    args=parser.parse_args()
    write(args.output,*bind(args.evidence_root)) if args.evidence_root else write(args.output)


if __name__=='__main__':
    main()
