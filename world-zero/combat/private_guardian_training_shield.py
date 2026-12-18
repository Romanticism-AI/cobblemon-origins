"""An exact private Stillwing bench: buy one plain shield with one authentic Q1 Timber."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from private_guardian_selection import BASE, DIR, LEASE, digest, pack_bytes, pinned, stage as stage_selection

NS='origins_private_guardian_training_shield'
SELECT='eb311fd7cb1db6dd3c40238f13bb6ba30d24ef1ea5bbfe56ab81519ace2a0cc2'
FROSTPINE='0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828'
REPAIR='59187fbabb8af8c7012d6f02ea6f8520b913428d2acc8daf83b46b595c3ff458'
OUT='ORIGINS-Private-Guardian-Training-Shield-OFF.zip'
SLOTS=tuple(f'{group}.{i}' for group,n in (('hotbar',9),('inventory',27)) for i in range(n))
TIMBER={grade:f'minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{grade}}}}}]'
        for grade in (1,2,3)}
AXE='minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}]'
SHIELD='minecraft:shield'
# Exact rollback only targets the reserved slot, verified empty immediately before creation.
OWNED='owgb.issued'
ARMED='score #armed owgb_gate matches 1'

def build(raw):
    if digest(pack_bytes(raw))!=SELECT:
        raise ValueError('exact Legacy Guardian trial required')
    with ZipFile(BytesIO(raw)) as z:
        for item,pin in [('Frostpine',FROSTPINE),('Repair-Kit',REPAIR)]:
            if digest(z.read(f'{DIR}/ORIGINS-Canonical-{item}-OFF.zip'))!=pin:
                raise ValueError('starter materials drift')
    f={}
    def fn(name,*lines): f[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def js(name,value): f[name]=json.dumps(value,sort_keys=True)+'\n'
    def need(condition): return f'execute unless {condition} run return 0'
    def call(name): return f'function {NS}:{name}'
    def say(text): return 'tellraw @s '+json.dumps({'text':text})
    prerequisites=(LEASE,'score #armed owgs_gate matches 1',
                   'score #armed owca_gate matches 1','score #armed owpa_gate matches 1',
                   'score #armed owxt_gate matches 1','score #armed owxft_gate matches 1',
                   'score #armed owxk_gate matches 1','score #talents owtal_gate matches 1')
    blank=('scoreboard players set #armed owgb_gate 0','scoreboard players reset * owgb_order')
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Stillwing training shield bench (OFF)'}})
    js('origins-private-guardian-training-shield.json',{'exact_base_sha256':BASE,'selection_sha256':SELECT,
        'shield':'minecraft:shield','private_only':True,'off_on_load':True,'price_q1_timber':1,'retain_any_grade_timber':2,
        'repeatable':False,'claimed_training_only':True,'delivery_slot_not_drop':True,'production_identity':None})
    for hook in ('load','tick'):
        js(f'data/minecraft/tags/function/{hook}.json',{'replace':False,'values':[NS+':'+hook]})
    fn('load',*(f'scoreboard objectives add owgb_{o} dummy' for o in ('gate','qty','q1','tmp','slot','placed','paid')),
       'scoreboard objectives add owgb_order trigger',*blank)
    fn('operator/arm',*(need(p) for p in prerequisites),need('dimension minecraft:overworld'),
       need('function origins_canonical_arrival:pad/articuno'),
       *blank,'scoreboard players set #armed owgb_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('scope',need(ARMED),*(need(p) for p in prerequisites),need('dimension minecraft:overworld'),
       need('entity @s[type=minecraft:player,gamemode=adventure,tag=owze.issued,nbt={OnGround:1b,DeathTime:0s},'
            'scores={owz_realm=1,owpa_home=1,owz_entry_safe=0,owzp_class=6,owzp_lv=2,owzp_xp=1,'
            'owzp_t2=1,owxw_r1=2,owze_dur=0..12},x=-1175.5,y=116,z=-501.5,distance=..1.25]'),
       need('function origins_canonical_class:court'),need('function origins_canonical_talents:eligible'),'return 1')
    fn('tick',need(ARMED),*(f'execute unless {p} run return run '+call('operator/disarm') for p in prerequisites),
       f'execute as @a at @s unless {call("scope")} run scoreboard players reset @s owgb_order',
       f'execute as @a at @s if {call("scope")} run {call("client")}')
    fn('client',need(call('scope')),
       f'execute if score @s owgb_order matches 1 run {call("order")}',
       'scoreboard players set @s owgb_order 0','scoreboard players enable @s owgb_order')
    quantities=[]
    for grade,item in TIMBER.items():
        quantities += ['scoreboard players set @s owgb_tmp 0',
            f'execute store result score @s owgb_tmp run clear @s {item} 0',
            'scoreboard players operation @s owgb_qty += @s owgb_tmp']
        if grade==1: quantities.append('scoreboard players operation @s owgb_q1 = @s owgb_tmp')
    fn('order',need(call('scope')),
       f'execute if entity @s[tag={OWNED}] run return run '+say('One training shield was already made for this profile.'),
       need('items entity @s weapon.mainhand '+AXE),'scoreboard players set @s owgb_qty 0',*quantities,
       'execute unless score @s owgb_qty matches 3.. run return run '+say('Bring three genuine Frostpine Timber; keep two for an axe repair.'),
       'execute unless score @s owgb_q1 matches 1.. run return run '+say('One of the three genuine pieces must be Q1 Timber.'),
       'scoreboard players set @s owgb_slot 0','scoreboard players set @s owgb_placed 0',
       *(f'execute if score @s owgb_slot matches 0 unless items entity @s {slot} * run '+call(f'place/{i}')
         for i,slot in enumerate(SLOTS,1)),
       'execute unless score @s owgb_slot matches 1..36 run return run '+say('Free a normal inventory slot. No Timber was spent.'),
       'scoreboard players set @s owgb_paid 0',
       f'execute store result score @s owgb_paid run clear @s {TIMBER[1]} 1',
       f'execute unless score @s owgb_paid matches 1 run return run {call("rollback")}',
       f'tag @s add {OWNED}',say('Training shield made. Two Timber remain reserved for axe repair.'),'return 1')
    for i,slot in enumerate(SLOTS,1):
        fn(f'place/{i}',
           f'execute unless items entity @s {slot} * store success score @s owgb_placed run item replace entity @s {slot} with {SHIELD} 1',
           f'execute if score @s owgb_placed matches 1 run scoreboard players set @s owgb_slot {i}')
    fn('rollback',*(f'execute if score @s owgb_slot matches {i} if items entity @s {slot} {SHIELD} run item replace entity @s {slot} with minecraft:air'
                    for i,slot in enumerate(SLOTS,1)),say('Payment failed. The training shield was withheld.'),'return 0')
    return f

def shield_bytes(raw):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for name,content in sorted(build(raw).items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fixture',type=Path)
    target=p.add_mutually_exclusive_group(required=True)
    target.add_argument('--out',type=Path)
    target.add_argument('--dry-stage',type=Path)
    p.add_argument('--server-jar',type=Path)
    p.add_argument('--guard-link',type=Path)
    a=p.parse_args()
    data=shield_bytes(pinned(a.fixture,BASE))
    if a.out:
        if a.server_jar or a.guard_link: p.error('scope inputs only with dry stage')
        with a.out.open('xb') as out: out.write(data)
    else:
        if not a.server_jar or not a.guard_link: p.error('full slice requires official server JAR and exact Guard Link')
        stage_selection(a.fixture,a.dry_stage,a.server_jar,a.guard_link)
        with (a.dry_stage/DIR/OUT).open('xb') as out: out.write(data)
        meta=a.dry_stage/'Private-Legacy-Guardian-Dry.json'
        content=json.loads(meta.read_bytes())
        content.update(training_shield_sha256=digest(data),pack_count=content['pack_count']+1)
        meta.write_text(json.dumps(content,indent=2,sort_keys=True)+'\n')
