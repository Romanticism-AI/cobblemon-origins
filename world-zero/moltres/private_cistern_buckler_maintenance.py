"""Offline exact private Blacksmith maintenance for a naturally worn Cistern Buckler."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from private_cistern_buckler import SHIELD, PICK, MODEL, WORKSHOP, BASE as STOCK_REGISTRY, canonical_pred

NS='origins_private_buckler_maintenance'
WORLD='d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296'
BUCKLER='001b7e2ebf9e96935fed8e8d86e29d9e606c391a8d68e0f64540dd948ca3d9b5'
DIR='ORIGINS-Private-Rehearsal/datapacks/'
TRIGGER='owbm_order'
ARMED='score #armed owbm_gate matches 1'
DAMAGE='Inventory[{Slot:-106b}].components."minecraft:damage"'
RESTORE=5
MAX_WEAR=335
STORAGE=NS+':txn'

def digest(b): return sha256(b).hexdigest()
def modifier(value):
    return '{"function":"minecraft:set_components","components":{"minecraft:damage":'+str(value)+'}}'

def build(raw,buckler):
    if digest(raw)!=WORLD or digest(buckler)!=BUCKLER:
        raise ValueError('exact consolidated rehearsal and native-verified OFF Buckler required')
    with ZipFile(BytesIO(raw)) as zip:
        if digest(zip.read(DIR+'ORIGINS-Canonical-Workshops-OFF.zip'))!=WORKSHOP:
            raise ValueError('unreviewed Workshop reserve')
    registry=STOCK_REGISTRY.read_bytes()
    if digest(registry)!='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6':
        raise ValueError('unreviewed Copper grade identity')
    copper=canonical_pred(json.loads(registry),'blackglass_copper',1)
    out={}
    def fn(name,*lines): out[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def js(path,v): out[path]=json.dumps(v,sort_keys=True)+'\n'
    def call(name): return f'function {NS}:{name}'
    def need(cond): return 'execute unless '+cond+' run return 0'
    def say(text): return 'tellraw @s '+json.dumps({'text':text})
    active=('score #armed owca_gate matches 1','score #armed owpa_gate matches 1','score #armed owxt_gate matches 1',
            'score #armed owcb_gate matches 1','score #moltres owrp_gate matches 1')
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Optional Emberwell Cistern Buckler maintenance (OFF)'}})
    js('origins-private-buckler-maintenance.json',{'base_sha256':WORLD,'buckler_sha256':BUCKLER,
        'workshop_sha256':WORKSHOP,'off_on_load':True,'paid_copper_q1':1,'minimum_q1_copper_before':4,
        'keep_usable_pick_reserve_q1':3,'pick_min_working_uses':0,'restores_native_damage':5,
        'cmd':MODEL,'native_played':False,'no_output_or_progression':True,'official_default':False})
    for hook in ('load','tick'):
        js(f'data/minecraft/tags/function/{hook}.json',{'replace':False,'values':[NS+':'+hook]})
    blank=('scoreboard players set #armed owbm_gate 0',f'scoreboard players reset * {TRIGGER}',
           f'data remove storage {STORAGE} payload')
    fn('load',*(f'scoreboard objectives add owbm_{x} dummy' for x in
                ('gate','q1','before','after','read','ok','paid')),
       f'scoreboard objectives add {TRIGGER} trigger',*blank)
    fn('operator/arm',*(need(g) for g in active),need('dimension minecraft:overworld'),
       need('function origins_canonical_arrival:pad/moltres'),*blank,
       'scoreboard players set #armed owbm_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('scope',need(ARMED),*(need(g) for g in active),need('dimension minecraft:overworld'),
       need('entity @s[type=minecraft:player,gamemode=adventure,tag=owcb.issued,tag=owxt.issued,tag=owrh.issued3,'
            'nbt={DeathTime:0s,OnGround:1b},scores={owz_realm=3,owpa_home=3,owzp_lv=3..10,owxw_r3=4,'
            'owrh_uses3=0..12,owrp_3_black=1..,owz_entry_safe=0},x=-895.5,y=104,z=673.5,distance=..1.25]'),
       need('function origins_canonical_class:eligible/starter_slot_1'),
       need('function origins_professions:court/moltres'),'return 1')
    fn('tick',need(ARMED),*(f'execute unless {g} run return run '+call('operator/disarm') for g in active),
       f'execute as @a at @s unless {call("scope")} run scoreboard players reset @s {TRIGGER}',
       f'execute as @a at @s if {call("scope")} run {call("client")}')
    fn('client',need(call('scope')),
       f'execute if score @s {TRIGGER} matches 1 run {call("maintain")}',
       f'scoreboard players set @s {TRIGGER} 0',f'scoreboard players enable @s {TRIGGER}')
    fn('maintain',need(call('scope')),need(f'score @s {TRIGGER} matches 1'),
       need('items entity @s weapon.mainhand '+PICK),
       'execute unless items entity @s weapon.offhand '+SHIELD+' run return run '+say('Hold your issued Cistern Buckler in the offhand.'),
       'scoreboard players set @s owbm_before 0',
       f'execute store result score @s owbm_before run data get entity @s {DAMAGE}',
       f'execute unless score @s owbm_before matches {RESTORE}..{MAX_WEAR} run return run '+say('The Buckler needs at least five native wear. No Copper spent.'),
       'scoreboard players set @s owbm_q1 0',
       f'execute store result score @s owbm_q1 run clear @s {copper} 0',
       'execute unless score @s owbm_q1 matches 4.. run return run '+say('Need four genuine Q1 Copper. Keep three for pick repair. No Copper spent.'),
       'scoreboard players operation @s owbm_after = @s owbm_before',
       f'scoreboard players remove @s owbm_after {RESTORE}',
       f'data remove storage {STORAGE} payload',
       f'execute store result storage {STORAGE} payload.before int 1 run scoreboard players get @s owbm_before',
       f'execute store result storage {STORAGE} payload.after int 1 run scoreboard players get @s owbm_after',
       'scoreboard players set @s owbm_ok 0',
       f'{call("modify")} with storage {STORAGE} payload',
       f'execute unless score @s owbm_ok matches 1 run return run {call("withhold")}',
       'scoreboard players set @s owbm_read 0',
       f'execute store result score @s owbm_read run data get entity @s {DAMAGE}',
       f'execute unless items entity @s weapon.offhand {SHIELD} run return run {call("rollback")}',
       f'execute unless score @s owbm_read = @s owbm_after run return run {call("rollback")}',
       'scoreboard players set @s owbm_paid 0',
       f'execute store result score @s owbm_paid run clear @s {copper} 1',
       f'execute unless score @s owbm_paid matches 1 run return run {call("rollback")}',
       f'data remove storage {STORAGE} payload',
       say('Cistern Buckler: five native wear repaired. One spare Q1 Copper spent.'),'return 1')
    fn('modify',f'$execute if items entity @s weapon.offhand {SHIELD} store success score @s owbm_ok run item modify entity @s weapon.offhand '+modifier('$(after)'))
    fn('restore',f'$execute if items entity @s weapon.offhand {SHIELD} run item modify entity @s weapon.offhand '+modifier('$(before)'))
    fn('withhold',f'data remove storage {STORAGE} payload','return 0')
    fn('rollback',f'{call("restore")} with storage {STORAGE} payload',
       f'data remove storage {STORAGE} payload',say('Buckler maintenance withheld. No Copper was retained.'),'return 0')
    return out

def bundle(raw,buckler):
    files=build(raw,buckler); stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('fixture','buckler','out'): p.add_argument(name,type=Path)
    a=p.parse_args()
    data=bundle(a.fixture.read_bytes(),a.buckler.read_bytes())
    with a.out.open('xb') as f: f.write(data)
    print(digest(data))
