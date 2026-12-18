"""One OFF supervised Frostiron loop; never grants legacy Mining authority."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from forge_shelf_trial import FACES,STAND,RECEIPTS,bind,pos
from forge_training_pick import SLOTS
from forge_economy import ORE

NS='origins_private_frostiron'
STORE=NS+':transaction'
GATE='owxfi_gate'
INPUT='owxfi_order'
ORE_MODEL,INGOT_MODEL=423213,423214
USES,WASTE,REPAIR,RENEW,LEASE=18,3,8,800,100
PICK='minecraft:stone_pickaxe[custom_model_data=423215,custom_data={origins_forge_training:{supervised:1b}}]'
NAME={'ore':ORE['Articuno'][0],'ingot':ORE['Articuno'][1]}


def stock(kind,display=False):
    carrier,model=('raw_iron',ORE_MODEL) if kind=='ore' else ('iron_ingot',INGOT_MODEL)
    data=f'origins_forge_training:{{{kind}:1b,realm:1,quality:1,owner:$(owner)}}'
    label=json.dumps({'text':NAME[kind]+' Q1 · Training'},ensure_ascii=False)
    return f'minecraft:{carrier}[custom_model_data={model},custom_data={{{data}}}'+(f",custom_name='{label}']" if display else ']')


def build():
    f={}
    def put(k,*lines):f[k]='\n'.join(lines)+'\n'
    def call(k):return f'function {NS}:{k}'
    def guard(test):return f'execute unless {test} run return 0'
    def say(t):return 'tellraw @s '+json.dumps({'text':t})
    def setv(k,n,a='@s'):return f'scoreboard players set {a} owxfi_{k} {n}'
    def add(k,n,a='@s'):return f'scoreboard players add {a} owxfi_{k} {n}'
    def op(a,k,b,j):return f'scoreboard players operation {a} owxfi_{k} = {b} owxfi_{j}'
    def score(k):return f'score #armed {k} matches 1'
    def tx(k):return call(k)+f' with storage {STORE} item'
    # Macros receive no client input. The marker and normal trigger dispatch
    # only choose fixed functions; positive issued identity is projected here.
    stamp=(f'data remove storage {STORE} item',
      f'execute store result storage {STORE} item.owner int 1 run scoreboard players get @s owze_id')
    clean=f'data remove storage {STORE} item'
    objectives='gate uses first now owner hits until next due placed slot paid count seen age'.split()
    clear_markers='execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxfi.vein]'
    put('load',*(f'scoreboard objectives add owxfi_{k} dummy' for k in objectives),f'scoreboard objectives add {INPUT} trigger',
        setv('gate',0,'#armed'),f'scoreboard players reset * {INPUT}','scoreboard players reset * owxfi_seen',
        clean,clear_markers,*(call('release/'+k) for k,*_ in FACES))
    deps=['owca_gate','owpa_gate','owxmf_gate','owxmp_gate']
    shape='function origins_private_forge_shelf:shape'
    put('operator/arm',guard('dimension minecraft:overworld'),*(guard(score(k)) for k in deps),guard(shape),
        setv('gate',1,'#armed'),'return 1')
    put('operator/disarm',setv('gate',0,'#armed'),clear_markers,clean,
        f'scoreboard players reset * {INPUT}','scoreboard players reset * owxfi_seen',
        *(call('release/'+k) for k,*_ in FACES),'return 1')
    put('profile',guard(score(GATE)),*(guard(score(k)) for k in deps),
        guard('function origins_private_forge_shelf:attempt/base'),guard('entity @s[tag=owxmp.issued]'),
        guard('score @s owxmp_given = @s owze_id'),
        *(guard(f'score @s {k} = @s owze_id') for k in RECEIPTS),'return 1')
    put('init',guard(f'items entity @s weapon.mainhand {PICK}'),
        'execute if score @s owxfi_first matches 1.. run return 0',
        'scoreboard players operation @s owxfi_first = @s owze_id',setv('uses',USES))
    tick=[f'execute unless {score(k)} in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxfi.vein]'
           for k in (GATE,*deps)]
    tick+=['execute store result score #clock owxfi_now run time query gametime']
    for k,feet,_,iron in FACES:
        x,y,z=feet
        here=(x+.5+.33*(iron[0]-x),y,z+.5+.33*(iron[2]-z))
        pref=f'execute in minecraft:overworld positioned {pos(here)} if {score(GATE)}'
        marker=f'@e[type=minecraft:interaction,tag=owxfi.{k},distance=..0.19,sort=nearest,limit=1]'
        near=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.78]'
        holder='#'+k
        tick.extend((
          f'{pref} unless {shape} run kill {marker}',
          f'{pref} if {shape} if entity @a[tag=owxmp.issued,gamemode=adventure,distance=..12,scores={{owz_realm=1}}] '
          f'unless entity {marker} run summon minecraft:interaction ~ ~ ~ '
          f'{{width:.51f,height:1.2f,response:1b,Tags:["owxfi.vein","owxfi.{k}"]}}',
          f'{pref} if {shape} as {marker} run '+call('node/'+k)))
        put('release/'+k,*(setv(s,0,holder) for s in ('owner','hits','until','next')))
        put('node/'+k,
            f'execute unless score {holder} owxfi_due matches 0.. run '+setv('due',0,holder),
            f'execute if score {holder} owxfi_owner matches 1.. if score {holder} owxfi_until <= #clock owxfi_now run '+call('release/'+k),
            f'execute if score {holder} owxfi_due matches 1.. if score {holder} owxfi_due <= #clock owxfi_now run '+setv('due',0,holder),
            f'execute if data entity @s attack on attacker if {call("profile")} if {near} if items entity @s weapon.mainhand {PICK} run '+call('hit/'+k),
            'execute if data entity @s attack run data remove entity @s attack')
        put('hit/'+k,guard(call('profile')),guard(near),guard(shape),guard(f'items entity @s weapon.mainhand {PICK}'),
            f'execute if score {holder} owxfi_due matches 1.. run return run '+say('This iron face is regrowing.'),
            f'execute if score {holder} owxfi_owner matches 1.. unless score {holder} owxfi_owner = @s owze_id run return run '+say('Another trainee holds this face.'),
            f'execute if score {holder} owxfi_next > #clock owxfi_now run return 0',
            call('init'),guard('score @s owxfi_first = @s owze_id'),
            'execute unless score @s owxfi_uses matches 3..18 run return run '+say('Fewer than three training uses remain. Reserve an ingot for maintenance.'),
            f'execute if score {holder} owxfi_hits matches 2 run return run '+call('harvest/'+k),
            guard(f'score {holder} owxfi_hits matches 0..1'),
            f'scoreboard players operation {holder} owxfi_owner = @s owze_id',
            add('hits',1,holder),op(holder,'until','#clock','now'),add('until',LEASE,holder),
            op(holder,'next','#clock','now'),add('next',6,holder),say('Training strike recorded.'))
        put('harvest/'+k,guard(f'score {holder} owxfi_owner = @s owze_id'),
            guard(f'score {holder} owxfi_due matches 0'),guard('score @s owxfi_uses matches 3..18'),
            *stamp,setv('placed',0),tx('deliver/ore'),clean,
            'execute unless score @s owxfi_placed matches 1 run return run '+say('Clear one main inventory slot. No training wear or node depletion.'),
            'scoreboard players remove @s owxfi_uses 3',op(holder,'due','#clock','now'),add('due',RENEW,holder),
            call('release/'+k),say('One Q1 Frostiron Ore · Training collected.'))
    put('deliver/ore',*(f'$execute if score @s owxfi_placed matches 0 unless items entity @s {slot} * '
        f'store success score @s owxfi_placed run item replace entity @s {slot} with {stock("ore",True)} 1' for slot in SLOTS))
    put('bench/eligible',guard(call('profile')),
        guard('function origins_private_forge_shelf:attempt/verified_work'),
        guard(f'items entity @s weapon.mainhand {PICK}'),'return 1')
    tick.extend((f'execute if {score(GATE)} as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if {call("bench/eligible")} run '+call('bench/desk'),
                 *(f'scoreboard players reset @a[scores={{{INPUT}={span}}}] {INPUT}' for span in ('1..','..-1'))))
    put('bench/desk',call('init'),
        f'execute if score @s {INPUT} matches 1..2 if score @s owxfi_seen matches 0.. run '+call('bench/choose'),
        op('@s','seen','#clock','now'),f'scoreboard players enable @s {INPUT}',
        'execute unless entity @s[tag=owxfi.intro] run '+say('Supervised forge only: /trigger owxfi_order set 1 smelts two own Ore; set 2 applies one own Ingot for eight uses. Reserve an Ingot for maintenance.'),
        'tag @s add owxfi.intro')
    put('bench/choose',guard(call('bench/eligible')),guard('score @s owxfi_first = @s owze_id'),
        op('@s','age','#clock','now'),'scoreboard players operation @s owxfi_age -= @s owxfi_seen',
        guard('score @s owxfi_age matches 0..1'),*stamp,
        f'execute if score @s {INPUT} matches 1 run '+tx('bench/smelt'),
        f'execute if score @s {INPUT} matches 2 run '+tx('bench/repair'),clean)
    put('bench/smelt',setv('count',0),f'$execute store result score @s owxfi_count run clear @s {stock("ore")} 0',
        'execute unless score @s owxfi_count matches 2.. run return run '+say('Need two own authentic Q1 training Ore.'),
        setv('slot',0),
        *(f'$execute if score @s owxfi_slot matches 0 unless items entity @s {slot} * run '+
          call(f'bench/place/{i}')+f' {{owner:$(owner)}}' for i,slot in enumerate(SLOTS,1)),
        'execute unless score @s owxfi_slot matches 1..36 run return run '+say('Clear one main inventory slot. No Ore was spent.'),
        setv('paid',0),f'$execute store result score @s owxfi_paid run clear @s {stock("ore")} 2',
        f'$execute unless score @s owxfi_paid matches 2 run return run {call("bench/rollback")} {{owner:$(owner)}}',
        say('Two own Q1 training Ore became one Q1 Frostiron Ingot · Training.'),
        'execute if score @s owxfi_uses matches 0..5 run '+say('Keep this Ingot for maintenance. Fewer than two fresh Ore can be mined on this budget.'))
    rollback=[]
    for i,slot in enumerate(SLOTS,1):
        put(f'bench/place/{i}',setv('placed',0),
            f'$execute unless items entity @s {slot} * store success score @s owxfi_placed run item replace entity @s {slot} with {stock("ingot",True)} 1',
            f'execute if score @s owxfi_placed matches 1 run '+setv('slot',i))
        rollback.append(f'$execute if score @s owxfi_slot matches {i} run {call(f"bench/undo/{i}")} {{owner:$(owner)}}')
        put(f'bench/undo/{i}',f'$execute unless items entity @s {slot} {stock("ingot")} run return 0',
            f'$execute if score @s owxfi_paid matches 1 run return run item replace entity @s {slot} with {stock("ore",True)} 1',
            f'item replace entity @s {slot} with minecraft:air')
    put('bench/rollback',*rollback,say('Smelt withheld; exact debit did not complete.'))
    put('bench/repair',
        'execute unless score @s owxfi_uses matches 0..10 run return run '+say('Wait until at least eight training uses are worn. No Ingot spent.'),
        setv('paid',0),f'$execute store result score @s owxfi_paid run clear @s {stock("ingot")} 1',
        'execute unless score @s owxfi_paid matches 1 run return run '+say('Need one own authentic Q1 training Ingot.'),
        add('uses',REPAIR),say('One own training Ingot restored eight training uses.'))
    put('tick',*tick)
    return f


def emit(evidence):
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Private supervised Frostiron training (OFF)'}}))
        for k in ('load','tick'):write(f'data/minecraft/tags/function/{k}.json',json.dumps({'values':[NS+':'+k]}))
        for k,v in sorted(build().items()):write(f'data/{NS}/function/{k}.mcfunction',v)
        write('origins-frostiron-training-source.json',json.dumps({'sites':FACES,'proved_dry_steps':evidence[2],
            'legacy_authority':False,'tier2_commercial_identity':False,'private_only':True},sort_keys=True))
    return stream.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fields',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    data=emit(bind(a.fields))
    with a.output.open('xb') as f:f.write(data)
    print(sha256(data).hexdigest())
