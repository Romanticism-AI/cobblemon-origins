"""Register only three explicitly reviewed rooted Frostpine Woodland sources."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from sparse_world import bounded_read, parse_masks, parse_job, strict, DRY
from harvest_feedback import actionbar, countdown
from stillwing_economy import give

NS='origins_canonical_frostpine'
O='owxft_'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
SOURCE={
    'frostwood_west':'e138d0218808186e174a9c4200de19c4a012e6484f171784181b433f00687511',
    'frostwood_east':'12a30a476e7c41c0c388c38f64f4079b7ae285a0dafd550dbf817008e0a25ef2',
}
# Rooted genuine trunks on three distinct sheltered shelves; no Hollow windthrow.
BINDINGS=(
    ('shoulder','Upper Tree Bank','frostwood_east',(-1252,107,-434),(-1253,107,-434),8),
    ('kettle','Kettle Rim','frostwood_west',(-1294,102,-420),(-1294,102,-421),9),
    ('outwash','Outwash Shoulder','frostwood_east',(-1250,101,-377),(-1251,101,-377),9),
)
START=(-1265,111,-474)
COOLDOWN=600
LEASE=100
SLOTS=tuple(f'{k}.{i}' for k,n in [('hotbar',9),('inventory',27)] for i in range(n))
AXE='minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}]'
TIMBER={q:give('stick',423211,f'timber:1b,quality:{q}',f'Frostpine Timber · Q{q}').removeprefix('give @s ').removesuffix(' 1')
        for q in (1,2,3)}


def walk(blocks,start):
    def stand(p):
        x,y,z=p
        return blocks.get((x,y-1,z)) in DRY and (x,y,z) not in blocks and (x,y+1,z) not in blocks
    if not stand(start):
        raise ValueError('No dry walking origin')
    reached={start:0}; queue=deque([start])
    while queue:
        x,y,z=queue.popleft()
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            for h in (y,y+1,y-1):
                p=u,h,v
                if p in reached or not stand(p):
                    continue
                if (h>y and (x,y+2,z) in blocks) or (h<y and (u,y+1,v) in blocks):
                    continue
                reached[p]=reached[x,y,z]+1
                queue.append(p)
    return reached


def bind(root):
    raw=bounded_read(root/'continent/Continental-Masks.json.gz')
    if sha256(raw).hexdigest()!=MASK:
        raise ValueError('Unreviewed canonical mask')
    masks=parse_masks(strict(raw))
    blocks={};owners={}
    for job,digest in SOURCE.items():
        fields=root/'fields-six' if (root/'fields-six').is_dir() else root/'fields'
        raw=bounded_read(fields/(job+'.json'))
        if sha256(raw).hexdigest()!=digest:
            raise ValueError('Unreviewed Frostpine Woodland job')
        ident,chunks=parse_job(strict(raw),MASK,masks)
        if ident!=job or any(c.realm!='articuno' for c in chunks):
            raise ValueError('Wrong woodland ownership')
        for c in chunks:
            for (x,y,z),material in c.cells.items():
                p=(c.cx*16+x,y,c.cz*16+z)
                if p in blocks:
                    raise ValueError('Overlapping authored operation')
                blocks[p]=material.removeprefix('minecraft:')
                owners[p]=ident
    outward=walk(blocks,START)
    seen=set();sites=[]
    for k,label,job,root,feet,height in BINDINGS:
        x,y,z=root
        sx,sy,sz=feet
        if root in seen or feet in seen or owners.get(root)!=job or owners.get((sx,sy-1,sz))!=job:
            raise ValueError('No exact unique woodland host/stance binding')
        if sy!=y or abs(sx-x)+abs(sz-z)!=1 or feet not in outward or START not in walk(blocks,feet):
            raise ValueError('No reciprocal rooted work face')
        rooted=blocks.get((x,y-1,z))
        if rooted not in DRY-{'stripped_spruce_log','packed_ice','blue_ice'}:
            raise ValueError('Not a grounded root')
        if any(blocks.get((x,y+i,z))!='stripped_spruce_log' for i in range(height)) or blocks.get((x,y+height,z))=='stripped_spruce_log':
            raise ValueError('No unique authentic tree shaft')
        if any((sx,sy+i,sz) in blocks for i in range(3)):
            raise ValueError('Work face obstructed')
        seen.update((root,feet))
        sites.append(dict(id=k,label=label,job=job,host=root,feet=feet,root_support=rooted,foot_support=blocks[sx,sy-1,sz],
                          shaft_height=height,woodland_dry_steps=outward[feet],job_sha256=SOURCE[job]))
    return sites


def build(sites=()):
    f={}
    def put(key,*lines):f[key]='\n'.join(lines)+'\n'
    def call(key):return f'function {NS}:{key}'
    def say(text):return 'tellraw @s '+json.dumps({'text':text})
    def guard(condition):return f'execute unless {condition} run return 0'
    def setv(key,value,owner='@s'):return f'scoreboard players set {owner} {O}{key} {value}'
    def add(key,value,owner='@s'):return f'scoreboard players add {owner} {O}{key} {value}'
    def op(a,ak,oper,b,bk):return f'scoreboard players operation {a} {O}{ak} {oper} {b} {O}{bk}'
    compiled='owner lock last due hits q now delta aim next paid phase'.split()
    put('load',*(f'scoreboard objectives add {O+k} dummy' for k in ['gate',*([*compiled,'wait'] if sites else [])]),
        setv('gate',0,'#armed'),*((setv('wait',20,'#twenty'),) if sites else ()))
    if not sites:
        put('tick','return 0')
        return f
    put('operator/arm',guard('score #armed owca_gate matches 1'),guard('score #armed owpa_gate matches 1'),
        guard('score #armed owxt_gate matches 1'),setv('gate',1,'#armed'),'return 1')
    put('operator/disarm',setv('gate',0,'#armed'),'return 1')
    tick=['execute in minecraft:overworld unless score #armed owca_gate matches 1 run kill @e[type=minecraft:interaction,tag=owxft.node]',
          'execute in minecraft:overworld unless score #armed owpa_gate matches 1 run kill @e[type=minecraft:interaction,tag=owxft.node]',
          'execute in minecraft:overworld unless score #armed owxt_gate matches 1 run kill @e[type=minecraft:interaction,tag=owxft.node]',
          'execute in minecraft:overworld unless score #armed owxft_gate matches 1 run kill @e[type=minecraft:interaction,tag=owxft.node]',
          *(guard(f'score #armed {g} matches 1') for g in ('owca_gate','owpa_gate','owxt_gate','owxft_gate')),
          'execute store result score #global owxft_now run time query gametime',
          op('#global','phase','=','#global','now'),setv('phase',10,'#ten'),
          op('#global','phase','%=','#ten','phase')]
    # Arm only explicit geometry-bound logical nodes; no scanning for matching blocks.
    for site in sites:
        k=site['id']; n='#ft_'+k; selector=f'@e[type=minecraft:interaction,tag=owxft.{k},distance=..0.20,sort=nearest,limit=1]'
        x,y,z=site['host']; sx,sy,sz=site['feet']
        loc=f'{sx+.5+.31*(x-sx):g} {sy:g} {sz+.5+.31*(z-sz):g}'
        local=f'@s[x={sx+.5},y={sy},z={sz+.5},distance=..0.79,tag=owze.issued,gamemode=adventure,scores={{owz_realm=1,owze_id=1..,owze_lvl=1..}}]'
        eligible='@a[gamemode=adventure,tag=owze.issued,distance=..14,scores={owz_realm=1,owze_id=1..}]'
        shape=(f'if loaded ~ ~ ~ if block {x} {y-1} {z} minecraft:{site["root_support"]} '
               + ' '.join(f'if block {x} {y+h} {z} minecraft:stripped_spruce_log' for h in (0,1,2))
               + f' if block {sx} {sy-1} {sz} minecraft:{site["foot_support"]} '
               + ' '.join(f'if block {sx} {sy+h} {sz} minecraft:air' for h in (0,1,2)))
        tick.extend([
            f'execute in minecraft:overworld positioned {loc} unless function {NS}:shape/{k} run kill {selector}',
            f'execute in minecraft:overworld positioned {loc} if function {NS}:shape/{k} if entity {eligible} unless entity {selector} '
            f'run summon minecraft:interaction ~ ~ ~ {{width:.55f,height:1.25f,response:1b,Tags:["owxft.node","owxft.{k}"]}}',
            f'execute in minecraft:overworld positioned {loc} if function {NS}:shape/{k} as {selector} run '+call('node/'+k)])
        put('shape/'+k,f'execute {shape} run return 1','return 0')
        put('node/'+k,
            add('owner',0,n),add('due',0,n),
            f'execute if score {n} {O}due matches 1.. if score {n} {O}due <= #global {O}now run '+call('ready/'+k),
            f'execute if score {n} {O}owner matches 1.. if score {n} {O}lock <= #global {O}now run '+call('release/'+k),
            f'execute if score #global {O}phase matches 0 if score {n} {O}due matches 0 unless score {n} {O}owner matches 1.. run particle minecraft:happy_villager ~ ~0.5 ~ 0.10 0.10 0.10 0 1 normal @a[distance=..12]',
            f'execute if score #global {O}phase matches 0 if score {n} {O}due matches 1.. run particle minecraft:smoke ~ ~0.3 ~ 0.08 0.08 0.08 0 1 normal @a[distance=..12]',
            op(n,'delta','=','#global','now'),op(n,'delta','-=',n,'last'),
            f'execute if score {n} {O}owner matches 1.. if score {n} {O}delta matches 8..14 run particle minecraft:crit ~ ~0.6 ~ 0.08 0.12 0.08 0 1 normal @a[distance=..7]',
            f'execute if data entity @s attack on attacker if entity {local} if function origins_canonical_class:eligible/starter_slot_1 if items entity @s weapon.mainhand {AXE} run '+call('hit/'+k),
            'execute if data entity @s attack run data remove entity @s attack')
        put('ready/'+k,setv('due',0,n),call('release/'+k))
        put('release/'+k,*(setv(s,v,n) for s,v in [('owner',0),('lock',0),('hits',0),('q',1),('last',0)]))
        put('recovering/'+k,*countdown(O,n,O+'due','#global',O+'now','Frostpine source · ready in '))
        put('claimed/'+k,*countdown(O,n,O+'lock','#global',O+'now','Claimed by another worker · releases in '))
        put('hit/'+k,
            f'execute if score {n} {O}due matches 1.. run return run '+call('recovering/'+k),
            f'execute if score {n} {O}owner matches 1.. unless score {n} {O}owner = @s owze_id run return run '+call('claimed/'+k),
            'execute unless score @s owze_dur matches 1..12 run return run '+say('This axe needs repair.'),
            f'execute if score @s {O}next > #global {O}now run return 0',
            f'execute if score {n} {O}hits matches 2 run return run '+call('finish/'+k),
            f'execute if score {n} {O}owner matches 0 run '+call('release/'+k),
            f'scoreboard players operation {n} {O}owner = @s owze_id',
            op(n,'lock','=','#global','now'),add('lock',LEASE,n),
            f'execute if score {n} {O}hits matches 1 if score {n} {O}delta matches 8..14 run '+add('q',1,n),
            op(n,'last','=','#global','now'),add('hits',1,n),call('wear'),
            actionbar('Work the node again when the sparks appear. Three hits harvest; the sparks mark the quality window.'))
        put('finish/'+k,
            guard(f'score {n} {O}owner = @s owze_id'),op('@s','aim','=',n,'q'),
            f'execute if score {n} {O}delta matches 8..14 run '+add('aim',1),
            setv('paid',0),
            *(f'execute if score @s {O}aim matches {q} run '+call('deliver/'+str(q)) for q in (1,2,3)),
            f'execute unless score @s {O}paid matches 1 run return run '+say('Free one inventory slot for timber; no wear spent.'),
            op(n,'due','=','#global','now'),add('due',COOLDOWN,n),call('release/'+k),call('wear'),
            say('Frostpine Timber harvested. The rooted trunk remains intact.'))
    put('wear','scoreboard players remove @s owze_dur 1',op('@s','next','=','#global','now'),add('next',6))
    for q,material in TIMBER.items():
        put('deliver/'+str(q),*(f'execute if score @s {O}paid matches 0 unless items entity @s {slot} * '
            f'store success score @s {O}paid run item replace entity @s {slot} with {material} 1' for slot in SLOTS))
    put('tick',*tick)
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--evidence-root',type=Path)
    a=p.parse_args()
    sites=bind(a.evidence_root) if a.evidence_root else []
    with ZipFile(a.output,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS canonical Frostpine gathering (off)'}}))
        for tag in ('load','tick'):
            write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,lines in sorted(build(sites).items()):
            write(f'data/{NS}/function/{name}.mcfunction',lines)
        if sites:
            write('origins-canonical-frostpine-evidence.json',json.dumps(sites,sort_keys=True))


if __name__=='__main__':
    main()
