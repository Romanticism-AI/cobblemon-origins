"""Optional paid ridge preparation. Never installs, starts a server or changes standard recipes."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from profession_chains import BASE as STOCK, canonical_pred

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
OVERLAY='60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1'
REGION='7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'
TREAD='ec89b12cd7df654ba9394ca0f380f3c98ba2905cc774d19d68902332896a8ce0'
WORKSHOP='aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562'
NS='origins_private_split_gauge_alchemist'
TRIGGER='owra_order'
EFFECT='minecraft:slow_falling'
DURATION={2:12,3:16}
COOLDOWN=800
PLACEMENT=(2332,169,-839)
SHEARS='minecraft:shears[custom_model_data=423230,custom_data~{origins_realm_harvest:{realm:2,tier:1,tool:1b}}]'
ARM='score #armed owra_gate matches 1'

def sha(v): return sha256(v).hexdigest()
def build(base,overlay,tread):
    if (sha(base),sha(overlay),sha(tread))!=(BASE,OVERLAY,TREAD):
        raise ValueError('exact previously played Gustbreak fixture and independent native tread required')
    with ZipFile(BytesIO(base)) as a,ZipFile(BytesIO(overlay)) as g:
        if sha(a.read('ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip'))!=WORKSHOP:
            raise ValueError('unreviewed canonical alchemy supplier')
        if sha(g.read('region/r.4.-2.mca'))!=REGION:
            raise ValueError('unreviewed ridge region')
    plan=json.loads(tread)
    if (plan['gauge'][:3]!=list(PLACEMENT) or [*PLACEMENT,'polished_andesite'] not in plan['out']
        or plan['targets']!=[[[2323,172,-843],'calcite'],[[2324,171,-836],'calcite'],[[2323,169,-840],'copper_block']]):
        raise ValueError('unreviewed Split Gauge footing or landmarks')
    stock=STOCK.read_bytes()
    if sha(stock)!='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6':
        raise ValueError('unreviewed canonical inventory identity')
    data=json.loads(stock)
    wrap=canonical_pred(data,'stormfern_wrap',1)
    fiber=canonical_pred(data,'stormfern_fiber',1)
    potion={q:canonical_pred(data,'reedlock_poultice',q) for q in DURATION}
    out={}
    def js(k,v): out[k]=json.dumps(v,sort_keys=True)+'\n'
    def fn(k,*lines):out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def need(cond): return 'execute unless '+cond+' run return 0'
    def call(k):return f'function {NS}:{k}'
    def say(line):return 'tellraw @s '+json.dumps({'text':line})
    deps=('score #armed owca_gate matches 1','score #armed owpa_gate matches 1',
          'score #armed owxt_gate matches 1','score #zapdos owrp_gate matches 1')
    clock='score #clock owra_now matches 0..2147482847'
    blank=('scoreboard players set #armed owra_gate 0',f'scoreboard players reset * {TRIGGER}',
           'scoreboard players reset * owra_seen')
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Split Gauge Alchemist preparation (OFF)'}})
    for hook in ('load','tick'):js(f'data/minecraft/tags/function/{hook}.json',{'replace':False,'values':[NS+':'+hook]})
    js('origins-split-gauge-alchemist.json',{'base':BASE,'region':REGION,'overlay':OVERLAY,'tread':TREAD,'workshop':WORKSHOP,
        'starts_off':True,'authored_personal_effect':EFFECT,'effect_seconds':DURATION,'cooldown':COOLDOWN,
        'q1_poultice_excluded':True,'preserve_exact_q1_wrap_or_two_q1_fiber':True,
        'new_recipe_stock_or_progression':False,'native_played':False,'production_allowed':False})
    fn('load',*(f'scoreboard objectives add owra_{k} dummy' for k in ('gate','now','seen','age','due','wrap','fiber','ok','paid')),
       f'scoreboard objectives add {TRIGGER} trigger',*blank)
    fn('operator/arm',*(need(k) for k in deps),need(call('terrain')),
       *blank,'scoreboard players set #armed owra_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    x,y,z=PLACEMENT
    fn('terrain',need('dimension minecraft:overworld'),need(f'loaded {x} {y} {z}'),
       need(f'block {x} {y-1} {z} minecraft:polished_andesite'),
       need(f'block {x} {y} {z} minecraft:air'),need(f'block {x} {y+1} {z} minecraft:air'),
       *(need(f'block {a} {b} {c} minecraft:{m}') for (a,b,c),m in plan['targets']),'return 1')
    fn('scope',need(ARM),*(need(k) for k in deps),need(clock),need(call('terrain')),
       need('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued2,nbt={OnGround:1b,DeathTime:0s},'
            'scores={owz_realm=2,owpa_home=2,owz_entry_safe=0,owxw_r2=4,owzp_lv=3..10,owrp_2_alch=1..,owrh_uses2=0..12},'
            f'x={x+.5},y={y},z={z+.5},distance=..0.42]'),
       need('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    fn('tick',need(ARM),*(f'execute unless {d} run return run '+call('operator/disarm') for d in deps),
       'execute store result score #clock owra_now run time query gametime',need(clock),
       f'execute as @a at @s unless {call("scope")} run {call("clear")}',
       f'execute as @a at @s if {call("scope")} run {call("client")}')
    fn('clear',f'scoreboard players reset @s {TRIGGER}','scoreboard players reset @s owra_seen')
    fn('client',need(call('scope')),
       *(f'execute if score @s {TRIGGER} matches {q} if score @s owra_seen matches 0.. run {call("fresh/"+str(q))}' for q in DURATION),
       f'scoreboard players set @s {TRIGGER} 0',f'scoreboard players enable @s {TRIGGER}',
       'scoreboard players operation @s owra_seen = #clock owra_now')
    fn('reserve','scoreboard players set @s owra_wrap 0','scoreboard players set @s owra_fiber 0',
       f'execute store result score @s owra_wrap run clear @s {wrap} 0',
       f'execute store result score @s owra_fiber run clear @s {fiber} 0',
       'execute if score @s owra_wrap matches 1.. run return 1',
       'execute if score @s owra_fiber matches 2.. run return 1','return 0')
    for grade,duration in DURATION.items():
        fn(f'fresh/{grade}','scoreboard players operation @s owra_age = #clock owra_now',
           'scoreboard players operation @s owra_age -= @s owra_seen',
           need('score @s owra_age matches 0..1'),'return run '+call(f'exchange/{grade}'))
        fn(f'exchange/{grade}',need(call('scope')),need(f'score @s {TRIGGER} matches {grade}'),
           need('items entity @s weapon.mainhand '+SHEARS),
           'scoreboard players add @s owra_due 0',
           'execute if score @s owra_due > #clock owra_now run return run '+say('Split Gauge preparation is recovering. No Poultice spent.'),
           f'execute if data entity @s active_effects[{{id:"{EFFECT}"}}] run return run '+say('Your current Slow Falling remains unchanged.'),
           f'execute unless items entity @s weapon.offhand {potion[grade]} run return run '+say('Hold one genuine matching Q2 or Q3 Reedlock Poultice.'),
           f'execute unless {call("reserve")} run return run '+say('Keep one genuine Q1 Wrap or two genuine Q1 Fiber for Shears repair. No Poultice spent.'),
           'scoreboard players set @s owra_ok 0',
           f'execute store success score @s owra_ok run effect give @s {EFFECT} {duration} 0 true',
           need('score @s owra_ok matches 1'),
           'scoreboard players set @s owra_paid 0',
           f'execute if items entity @s weapon.offhand {potion[grade]} store success score @s owra_paid run item modify entity @s weapon.offhand origins_professions:consume_one',
           f'execute unless score @s owra_paid matches 1 run return run {call("rollback")}',
           'scoreboard players operation @s owra_due = #clock owra_now',
           f'scoreboard players add @s owra_due {COOLDOWN}',
           say(f'Split Gauge preparation: one Q{grade} Poultice spent for {duration} seconds of Slow Falling.'),'return 1')
    fn('rollback',f'effect clear @s {EFFECT}',say('Payment failed. Preparation withheld.'),'return 0')
    return out

def zip_bytes(base,overlay,tread):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(build(base,overlay,tread).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('base','overlay','tread','out'): p.add_argument(name,type=Path)
    a=p.parse_args()
    data=zip_bytes(a.base.read_bytes(),a.overlay.read_bytes(),a.tread.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(sha(data))
