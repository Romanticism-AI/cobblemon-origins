"""Exact optional Cook field service: exchange one earned Cake for a short shore swim provision."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

BASE='46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18'
SEALED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
WET='a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa'
NS='origins_private_shore_pith'
P=f'data/{NS}/function/'
CAKE='minecraft:bread[custom_model_data=423245,custom_data={origins_craft:{key:"meltwater_cake",quality:1}}]'
TRIGGER='owcp_meal'
EFFECT='minecraft:water_breathing'
DURATION=10
COOLDOWN=900
ARM='score #armed owcp_gate matches 1'
SITE=(-1287,105,-440)

def digest(data): return sha256(data).hexdigest()

def build(raw):
    if digest(raw)!=BASE:
        raise ValueError('exact previously played Cook practice package required, never co-install')
    with ZipFile(BytesIO(raw)) as archive:
        if len(set(archive.namelist()))!=len(archive.namelist()): raise ValueError('duplicate source members')
        files={path:archive.read(path) for path in archive.namelist()}
    geometry=json.loads(files['origins-shore-pith-proof.json'])
    if (geometry['source']['rehearsal_sha256']!=SEALED or list(SITE) not in geometry['wet']['bank_stances']
        or [SITE[0],SITE[1]-1,SITE[2]] not in geometry['wet']['same_height_tuff_rim_keep']):
        raise ValueError('exact reviewed bank stance and untouched rim required')
    legit=files[P+'cook/place/1.mcfunction'].decode()
    if CAKE[:-1] not in legit or 'Meltwater Trail Cake Q1' not in legit:
        raise ValueError('genuine approved Q1 bread identity drift')
    if not files[P+'cook/order.mcfunction'].count(b'owxsh_paid matches 2')==1:
        raise ValueError('paid source transaction drift')
    def put(name,*lines): files[P+name+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    def call(name): return f'function {NS}:{name}'
    def need(cond): return 'execute unless '+cond+' run return 0'
    def say(text): return 'tellraw @s '+json.dumps({'text':text})
    x,y,z=SITE
    clock='score #clock owxsh_now matches 0..2147482747'
    baseline=('score #armed owxsh_gate matches 1','score #armed owxsh_cook matches 1',
              'score #armed owca_gate matches 1','score #armed owpa_gate matches 1')
    foot=('dimension minecraft:overworld',f'loaded {x} {y} {z}',
          f'block {x} {y-1} {z} minecraft:tuff',f'block {x} {y} {z} minecraft:air',
          f'block {x} {y+1} {z} minecraft:air',call('plants'))
    files[P+'load.mcfunction']+=(
        'scoreboard objectives add owcp_gate dummy\n'
        'scoreboard objectives add owcp_due dummy\n'
        'scoreboard objectives add owcp_ok dummy\n'
        'scoreboard objectives add owcp_paid dummy\n'
        'scoreboard objectives add owcp_count dummy\n'
        'scoreboard objectives add owcp_seen dummy\n'
        'scoreboard objectives add owcp_age dummy\n'
        f'scoreboard objectives add {TRIGGER} trigger\n'
        f'{call("operator/disarm_field_provision")}\n').encode()
    files[P+'tick.mcfunction']+=(f'{call("field/tick")}\n').encode()
    put('operator/arm_field_provision',*(need(c) for c in baseline+foot),need(clock),
        'scoreboard players set #armed owcp_gate 1','return 1')
    put('operator/disarm_field_provision','scoreboard players set #armed owcp_gate 0',
        f'scoreboard players reset * {TRIGGER}','scoreboard players reset * owcp_seen','return 1')
    put('field/scope',need(ARM),*(need(c) for c in baseline+foot),need(clock),
        need(call('profile')),
        need(f'entity @s[gamemode=adventure,nbt={{OnGround:1b,DeathTime:0s}},'
             f'scores={{owz_realm=1,owpa_home=1,owz_entry_safe=0}},x={x+.5},y={y},z={z+.5},distance=..0.42]'),
        need('score @s owxsh_observed = @s owze_id'),need('score @s owxsh_pract matches 1..3'),'return 1')
    put('field/tick',need(ARM),
        *(f'execute unless {c} run return run '+call('operator/disarm_field_provision') for c in (*baseline,clock)),
        f'execute as @a at @s unless {call("field/scope")} run {call("field/clear")}',
        f'execute as @a at @s if {call("field/scope")} run {call("field/client")}')
    put('field/clear',f'scoreboard players reset @s {TRIGGER}','scoreboard players reset @s owcp_seen')
    put('field/client',need(call('field/scope')),
        f'execute if score @s {TRIGGER} matches 1 if score @s owcp_seen matches 0.. run {call("field/fresh")}',
        f'scoreboard players set @s {TRIGGER} 0',f'scoreboard players enable @s {TRIGGER}',
        'scoreboard players operation @s owcp_seen = #clock owxsh_now')
    put('field/fresh','scoreboard players operation @s owcp_age = #clock owxsh_now',
        'scoreboard players operation @s owcp_age -= @s owcp_seen',
        need('score @s owcp_age matches 0..1'),'return run '+call('field/exchange'))
    put('field/exchange',need(call('field/scope')),need(f'score @s {TRIGGER} matches 1'),
        'scoreboard players add @s owcp_due 0',
        'execute if score @s owcp_due > #clock owxsh_now run return run '+say('Field provision is still recovering. No Cake spent.'),
        f'execute if data entity @s active_effects[{{id:"{EFFECT}"}}] run return run '+say('You already have Water Breathing. No Cake spent.'),
        'scoreboard players set @s owcp_count 0',
        f'execute store result score @s owcp_count run clear @s {CAKE} 0',
        'execute unless score @s owcp_count matches 1.. run return run '+say('Bring one genuine Meltwater Trail Cake Q1. No Cake spent.'),
        'scoreboard players set @s owcp_ok 0',
        f'execute store success score @s owcp_ok run effect give @s {EFFECT} {DURATION} 0 true',
        need('score @s owcp_ok matches 1'),
        'scoreboard players set @s owcp_paid 0',
        f'execute store result score @s owcp_paid run clear @s {CAKE} 1',
        f'execute unless score @s owcp_paid matches 1 run return run {call("field/rollback")}',
        'scoreboard players operation @s owcp_due = #clock owxsh_now',
        f'scoreboard players add @s owcp_due {COOLDOWN}',
        say('Meltwater field provision: one Cake spent for 10 seconds of Water Breathing.'),'return 1')
    # Synchronous transaction: valid only when originally no Water Breathing.
    # Failed debit clears only this newly staged effect before the next world tick.
    put('field/rollback',f'effect clear @s {EFFECT}',say('Cake payment did not complete; provision withheld.'),'return 0')
    files['origins-shore-cook-field-provision.json']=(json.dumps({'based_on':BASE,'sealed_base_sha256':SEALED,
        'wet_geometry_sha256':WET,'bank_feet':SITE,'off_on_load':True,'private_only':True,
        'requires_own_paid_practice':True,'cake_debit':1,'stock_from_existing_cook':True,'one_use_no_item_output':True,
        'effect':EFFECT,'duration_seconds':DURATION,'cooldown_ticks':COOLDOWN,
        'does_not_reset_cooldown_on_disarm':True,'regular_bread_use_unchanged':True,
        'no_rank_or_fishing_or_cobblemon':True,'native_played':False},sort_keys=True)+'\n').encode()
    return files

def bundle(raw):
    files=build(raw)
    out=BytesIO()
    with ZipFile(out,'w') as zip:
        for name,value in sorted(files.items()):
            zip.writestr(ZipInfo(name,(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    data=bundle(a.source.read_bytes())
    with a.out.open('xb') as out: out.write(data)
    print(digest(data))
