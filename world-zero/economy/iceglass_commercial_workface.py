"""OFF Iceglass native player input bridge; never an alternative inventory writer."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from iceglass_commercial_miner import GEOMETRY, REGION, FACE, STANCE, CURVE, BENCH

NS='origins_iceglass_commercial'
STORE=NS+':mailbox'
TAG='owic.face'
GATE='owic_gate'
INPUT='owic_order'
EVIDENCE=Path(__file__).resolve().parents[1]/'qa/evidence/Iceglass-Frostiron-Workface-Offline.json'
DEPS=('owca_gate','owpa_gate','owxmf_gate')
MARKER=(-1692.81,85.18,-1966.5)
ORDERS={1:('issue',0),2:('smelt',1),3:('smelt',2),4:('smelt',3),
        5:('repair',1),6:('repair',2),7:('repair',3),8:('recovery',1)}

def pos(p):return ' '.join(map(str,p))
def near(p):return f'entity @s[x={p[0]+.5},y={p[1]},z={p[2]+.5},distance=..0.72]'
def guard(p):return 'execute unless '+p+' run return 0'
def call(k):return f'function {NS}:{k}'
def say(s):return 'tellraw @s '+json.dumps({'text':s})
def check_geometry(raw):
    if sha256(raw).hexdigest()!=GEOMETRY:raise ValueError('exact reviewed Iceglass archive required')
    with ZipFile(BytesIO(raw)) as z:
        if sha256(z.read('region/r.-4.-4.mca')).hexdigest()!=REGION:raise ValueError('exact Iceglass workface region required')

def compile_pack():
    e=json.loads(EVIDENCE.read_bytes())['geometry']
    if (e['archive'],e['newRegion'],tuple(e['workFeet']),tuple(e['visibleInertFace']),e['faceBlock'])!=(GEOMETRY,REGION,STANCE,FACE,'minecraft:terracotta'):
        raise ValueError('signed geometry evidence mismatch')
    f={}
    def put(k,*v):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(v)+'\n'
    armed=f'score #armed {GATE} matches 1'
    host='score #native_host owic_host matches 1'
    deps=[f'score #armed {k} matches 1' for k in DEPS]
    clear=f'execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag={TAG}]'
    marker=f'@e[type=minecraft:interaction,tag={TAG},distance=..0.12]'
    scope=f'execute in minecraft:overworld positioned {pos(MARKER)}'
    prefix=(guard(armed),guard(host),*(guard(d) for d in deps))
    put('load',*(f'scoreboard objectives add owic_{k} dummy' for k in ('gate','host','now','count','seen','oldleave','age','op','ok')),
        'scoreboard objectives add owic_leave minecraft.custom:minecraft.leave_game',
        f'scoreboard objectives add {INPUT} trigger',
        f'scoreboard players set #armed {GATE} 0','scoreboard players set #native_host owic_host 0',
        f'scoreboard players reset * {INPUT}','scoreboard players reset * owic_seen',
        clear,
        # Existing unacknowledged request survives reload; it must be consumed
        # by the independently mounted native host, not overwritten or replayed.
        'return 1')
    put('operator/arm',guard('dimension minecraft:overworld'),guard(host),*(guard(d) for d in deps),
        guard(call('shape')),f'scoreboard players set #armed {GATE} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {GATE} 0',clear,
        f'scoreboard players reset * {INPUT}','scoreboard players reset * owic_seen','return 1')
    floor=(STANCE[0],STANCE[1]-1,STANCE[2])
    put('shape',guard('dimension minecraft:overworld'),guard(f'loaded {pos(FACE)}'),
        guard(f'loaded {pos(STANCE)}'),guard(f'block {pos(FACE)} minecraft:terracotta'),
        guard(f'block {pos(floor)} minecraft:andesite'),
        *(guard(f'block {pos((STANCE[0],STANCE[1]+h,STANCE[2]))} minecraft:air') for h in (0,1)),
        'return 1')
    put('profile',*prefix,guard('dimension minecraft:overworld'),
        guard('entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}]'),
        guard('function origins_private_forge_shelf:attempt/base'),
        guard('score @s owsuv_step matches 3..7'),guard('score @s owzp_class matches 1..5'),
        *(guard(f'score @s owxmf_{k} = @s owze_id') for k in ('west','lee','upper')),
        *(f'execute if score @s owzp_lv matches {lv} if score @s owzp_xp matches {CURVE[lv-1]}..{CURVE[lv]-1 if lv<10 else 45} run return 1' for lv in range(6,11)),
        'return 0')
    put('bench/eligible',guard(call('profile')),guard(near(BENCH)),
        guard('function origins_private_forge_shelf:attempt/verified_work'),'return 1')
    put('tick',*(f'execute unless {p} in minecraft:overworld run kill @e[type=minecraft:interaction,tag={TAG}]' for p in (armed,host,*deps)),
        *prefix,'execute store result score #now owic_now run time query gametime',
        'execute unless score #now owic_now matches 0..2147483000 run return run '+call('operator/disarm'),
        f'{scope} unless {call("shape")} run kill {marker}',
        f'{scope} if {call("shape")} if entity @a[gamemode=adventure,distance=..12,scores={{owz_realm=1}}] unless entity {marker} run summon minecraft:interaction ~ ~ ~ {{width:0.36f,height:1.0f,response:1b,Tags:["{TAG}"]}}',
        f'{scope} store result score #marker owic_count if entity {marker}',
        f'{scope} unless score #marker owic_count matches 1 run kill {marker}',
        f'{scope} if score #marker owic_count matches 1 if {call("shape")} as {marker} at @s run '+call('native/read'),
        f'execute as @a[gamemode=adventure,scores={{owz_realm=1}}] at @s if {call("bench/eligible")} run '+call('bench/desk'),
        *(f'scoreboard players reset @a[scores={{{INPUT}={span}}}] {INPUT}' for span in ('1..','..-1')))
    # Marker context captured before on attacker; packet's attacker UUID and
    # long timestamp are native Interaction NBT, not trigger payload.
    put('native/read',guard('data entity @s attack'),
        f'execute unless data storage {STORE} request run '+call('native/open'),
        'data remove entity @s attack','return 1')
    put('native/open',f'data remove storage {STORE} scratch',
        f'data modify storage {STORE} scratch.marker set from entity @s UUID',
        f'data modify storage {STORE} scratch.attacker set from entity @s attack.player',
        f'data modify storage {STORE} scratch.hitTick set from entity @s attack.timestamp',
        f'execute if data storage {STORE} scratch.marker if data storage {STORE} scratch.attacker if data storage {STORE} scratch.hitTick on attacker at @s run '+call('native/strike'),
        f'data remove storage {STORE} scratch')
    put('native/strike',guard(call('profile')),guard(near(STANCE)),guard(call('shape')),
        guard('items entity @s weapon.mainhand minecraft:stone_pickaxe[custom_model_data=423215,custom_data~{origins_forge:{tier:2,realm:1,commercial:1b}}]'),
        f'execute if data storage {STORE} request run return 0',
        f'data modify storage {STORE} request set value {{schema:1,complete:0b,action:"strike",grade:0}}',
        f'data modify storage {STORE} request.marker set from storage {STORE} scratch.marker',
        f'data modify storage {STORE} request.attacker set from storage {STORE} scratch.attacker',
        f'data modify storage {STORE} request.hitTick set from storage {STORE} scratch.hitTick',
        call('request/stamp'),say('Frostiron strike submitted for verification.'))
    put('request/stamp',f'data modify storage {STORE} request.player set from entity @s UUID',
        f'execute store result storage {STORE} request.profile int 1 run scoreboard players get @s owze_id',
        f'execute store result storage {STORE} request.observedTick int 1 run scoreboard players get #now owic_now',
        f'data modify storage {STORE} request.position set from entity @s Pos',
        f'data modify storage {STORE} request.complete set value 1b')
    put('bench/desk','scoreboard players add @s owic_leave 0',
        f'execute if score @s {INPUT} matches 1..8 run '+call('bench/choose'),
        'scoreboard players operation @s owic_seen = #now owic_now',
        'scoreboard players operation @s owic_oldleave = @s owic_leave',
        f'scoreboard players enable @s {INPUT}',
        'execute unless entity @s[tag=owic.intro] run '+say('Hangingwater Forge: /trigger owic_order set 1 requests an earned Moraine Pick; 2–4 smelt Q1–Q3; 5–7 repair Q1–Q3; 8 mixed recovery. Only a verified native host can settle the order.'),
        'tag @s add owic.intro')
    put('bench/choose',guard(call('bench/eligible')),
        guard('score @s owic_oldleave = @s owic_leave'),
        'scoreboard players operation @s owic_age = #now owic_now',
        'scoreboard players operation @s owic_age -= @s owic_seen',
        guard('score @s owic_age matches 0..1'),
        f'execute if data storage {STORE} request run return run '+say('A commercial request is pending; no material has been spent.'),
        *(f'execute if score @s {INPUT} matches {n} run return run '+call(f'bench/order/{n}') for n in ORDERS))
    for n,(action,q) in ORDERS.items():
        put(f'bench/order/{n}',guard(call('bench/eligible')),
            f'execute if data storage {STORE} request run return 0',
            f'data modify storage {STORE} request set value {{schema:1,complete:0b,action:"{action}",grade:{q}}}',
            call('request/stamp'),say('Commercial forge request submitted for verification.'))
    f['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'OFF Iceglass commercial input bridge — native host required'}})
    for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[f'{NS}:{k}']})
    f['origins-iceglass-commercial-input.json']=json.dumps({'schema':'origins/iceglass-commercial-input/1','active':False,'nativeHostMounted':False,'mutationAuthority':False,'archive':GEOMETRY,'region':REGION,'workFeet':STANCE,'face':FACE,'marker':MARKER,'durableSingleMailbox':STORE,'notes':'Request is an observation only; native host must independently match device/session/world/callback evidence, validate exact item and serial, commit atomic native inventory receipt and clear exact request. No in-pack issuer, wear, grade, stock, XP or delivery.'},sort_keys=True)
    b=BytesIO()
    with ZipFile(b,'w',compression=ZIP_DEFLATED) as z:
        for k,v in sorted(f.items()):
            i=ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)
    return b.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--geometry',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();check_geometry(a.geometry.read_bytes())
    raw=compile_pack()
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest())
