"""Optional signed-site paid Blacksmith loop and one-use portable emergency repair."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_stormfern import NS as FERN_NS, TOOL, wrap
from crafting_profession_levels import CURVE, G as XP_GATE, GAIN
from workshop_paid_delivery import P,N,SLOTS,PAID,SLOT,DEBIT
from zapdos_blacksmith_foundation import SOURCE, PRACTICE, OUTPUT as MOLD, GATE as FOUNDATION_GATE

WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
CLAY_PACK='8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f'
STORMFERN='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
HERE='training/lockbank_edge_shim'
G='owles_gate'; R='owles_repair'; SEEN='owles_seen'; LEFT='owles_left'; WITNESS='owles_paid'; FIRST='owles_first'
WEAR='owrh_uses2'; CHECK='owles_count'; AGE='owles_age'
CODE=352
TAG='{origins_training:{recipe:"lockbank_edge_shim",quality:1}}'
SHIM=f'minecraft:brick[custom_data={TAG},max_stack_size=1]'
OUT=SHIM[:-1]+',custom_name=\'{"text":"Lockbank Edge Shim Q1"}\']'
PRACTICE_CAP=3
GAIN_XP=8
COST=(2,1)
HOLDER='@s[type=minecraft:player,gamemode=adventure,x=1398.5,y=67,z=318.5,distance=..0.79,scores={owz_realm=2,owzp_lv=3..,owz_entry_safe=..0},nbt={OnGround:1b,DeathTime:0s}]'


def need(ok,why):
    if not ok:raise ValueError(why)


def read(raw,pin):
    need(sha256(raw).hexdigest()==pin,'exact OFF V5 dependency required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'ambiguous dependency member')
        return {k:z.read(k) for k in z.namelist()}


def say(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
def call(k):return f'function {N}:{HERE}/{k}'
def guard(s):return f'execute unless {s} run return 0'
def setv(k,n):return f'scoreboard players set @s {k} {n}'
def counter(pred):return f'execute store result score @s {CHECK} run clear @s {pred} 0'


def build(workshop,clay,stormfern):
    files=read(workshop,WORKSHOP)
    clay_files=read(clay,CLAY_PACK)
    fern=read(stormfern,STORMFERN)
    proof=json.loads(clay_files['origins-lockbank-clay.json'] if 'origins-lockbank-clay.json' in clay_files else
                     next(v for k,v in clay_files.items() if k.startswith('origins-lockbank-') and k.endswith('.json')))
    geo=proof['source']
    need((geo['host'],geo['stand_feet'],geo['standing_support'],proof['regenTicks'],proof['nodes'])==
         ([1397,66,318],[1398,67,318],'minecraft:andesite',650,1)
         and proof['requiresExternalMinerAuthority'] is True,'Lockbank field geometry/protection changed')
    need(f'scoreboard players add @s {WEAR} 8'.encode() in
         fern[f'data/{FERN_NS}/function/service/grade/1.mcfunction'],'paid Stormkeeper service ABI changed')
    need(not any(HERE.encode() in v or G.encode() in v for v in files.values()),'shim namespace in use')

    def member(k):return P+k+'.mcfunction'
    def put(k,*rows):
        path=member(k)
        need(path not in files,'existing shim function')
        files[path]=('\n'.join(rows)+'\n').encode()
    def extension(k,*rows):files[member(k)]+=('\n'.join(rows)+'\n').encode()
    def new(k,*rows):put(HERE+'/'+k,*rows)

    old=files[member(SOURCE)].decode().splitlines()
    materials=tuple(re.findall(r'run clear @s (.*) 0$',x)[0] for x in old
                    if x.startswith('execute store result score @s owrp_count run clear @s '))
    need(len(materials)==2 and '423250' in materials[0] and '423231' in materials[1],
         'canonical foundation ingredients changed')
    shared_guard=tuple(old[:old.index(guard('score @s owrp_input matches 351'))])
    stage=guard('score #lockbank_seam owzs_stage matches 2')
    armed=guard(f'score #armed {G} matches 1')
    base=(armed,stage,*shared_guard)
    extension('load',*(f'scoreboard objectives add {o} dummy' for o in (G,SEEN,LEFT,WITNESS,FIRST,CHECK,AGE)),
              f'scoreboard objectives add {R} trigger',f'scoreboard players set #armed {G} 0',
              f'scoreboard players reset * {R}',f'scoreboard players reset * {SEEN}',f'scoreboard players reset * {WITNESS}')
    new('arm',guard('dimension minecraft:overworld'),guard('score #armed owca_gate matches 1'),
        guard('score #armed owpa_gate matches 1'),guard('score #zapdos owrp_gate matches 1'),
        guard(f'score #armed {FOUNDATION_GATE} matches 1'),stage,f'scoreboard players set #armed {G} 1','return 1')
    new('disarm',f'scoreboard players set #armed {G} 0',f'scoreboard players reset * {R}',
        f'scoreboard players reset * {SEEN}',f'scoreboard players reset * {WITNESS}','return 1')
    player=files[member('player/zapdos')].decode().splitlines()
    reset='scoreboard players set @s owrp_input 0'
    need(player.count(reset)==1 and player[1]=='execute if score @s owrp_input matches 1.. run function origins_professions:request/fresh'
         and not any(f'matches {CODE}' in x for x in player),'Workshop input ownership changed')
    player.insert(player.index(reset),f'execute if score @s owrp_input matches {CODE} run '+call('craft'))
    files[member('player/zapdos')]=('\n'.join(player)+'\n').encode()
    menu=[{'text':'Lockbank Edge Shim: 2 Q1 Clay + 1 Q1 Fiber. Keep a Q1 Wrap and hold your paid mold. '},
          {'text':'[Make one]','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger owrp_input set {CODE}'}}]
    extension('menu/zapdos',f'execute if score #armed {G} matches 1 if score @s {PRACTICE} matches 1..{PRACTICE_CAP} run tellraw @s '+json.dumps(menu))

    def short(check,msg):return f'execute unless {check} run return run '+say(msg)
    pre=[*base,guard(f'score @s owrp_input matches {CODE}'),setv('owrp_input',0),
         guard(f'score @s {PRACTICE} matches 1..{PRACTICE_CAP}'),
         short(f'items entity @s weapon.mainhand {MOLD}','Hold the Sluice Casting Mold from your paid foundation.'),
         setv(PAID,0),setv(WITNESS,0),setv('owrp_ok',0),setv(SLOT,0),
         counter(wrap(1)),short(f'score @s {CHECK} matches 1..','Keep an authentic Q1 Stormfern Wrap for normal repairs.')]
    for material,n in zip(materials,COST,strict=True):
        pre.extend((counter(material),short(f'score @s {CHECK} matches {n}..','Missing exact Q1 clay or fiber; nothing spent.')))
    pre.append(short(f'function {N}:conservation/select_slot','Free one main inventory slot; nothing spent.'))
    for material,n in zip(materials,COST,strict=True):
        pre.extend((setv(DEBIT,0),f'execute store result score @s {DEBIT} run clear @s {material} {n}',
                    short(f'score @s {DEBIT} matches {n}','Payment unconfirmed. No shim or practice issued.')))
    pre.extend((setv(PAID,CODE),call('deliver'),guard('score @s owrp_ok matches 1'),
                setv(WITNESS,CODE),call('award'),say('Lockbank Edge Shim crafted. Your Wrap reserve was not used.')))
    new('craft',*pre)
    new('deliver',guard(f'score @s {PAID} matches {CODE}'),setv(PAID,0),setv('owrp_ok',0),
        *(f'execute if score @s {SLOT} matches {i} unless items entity @s {slot} * store success score @s owrp_ok '
          f'run item replace entity @s {slot} with {OUT} 1' for i,slot in enumerate(SLOTS,1)),
        f'scoreboard players reset @s {SLOT}')
    new('award',guard(f'score @s {WITNESS} matches {CODE}'),setv(WITNESS,0),guard('score @s owrp_ok matches 1'),
        *base,f'execute if score @s {PRACTICE} matches 1..{PRACTICE_CAP-1} run scoreboard players add @s {PRACTICE} 1',
        guard(f'score #armed {XP_GATE} matches 1'),f'scoreboard players add @s {FIRST} 0',
        guard(f'score @s {FIRST} matches 0..1'),'scoreboard players add @s owcpx_black_xp 0',
        guard(f'score @s owcpx_black_xp matches 0..{CURVE[-1]}'),setv(GAIN,GAIN_XP),
        f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} {GAIN_XP}',setv(FIRST,1),
        'return run function origins_professions:craft_profession/commit/black')

    shape=(guard('loaded 1398 67 318'),guard('block 1397 66 318 minecraft:clay'),
           guard('block 1398 66 318 minecraft:andesite'),guard('block 1398 67 318 minecraft:air'),
           guard('block 1398 68 318 minecraft:air'),guard('block 1397 67 318 minecraft:air'))
    gates=tuple(guard(f'score #armed {k} matches 1') for k in ('owca_gate','owpa_gate','owxt_gate','owxsf_gate'))
    new('field/eligible',armed,stage,*gates,guard('dimension minecraft:overworld'),
        guard(f'entity {HOLDER}'),'execute if entity @s[nbt={Health:0.0f}] run return 0',
        *shape,guard(f'function {FERN_NS}:eligible'),'return 1')
    new('field/repair',guard(f'score @s {R} matches 1'),guard(call('field/eligible')),
        guard(f'score @s {LEFT} = @s owrp_leaves'),guard(f'score @s {SEEN} matches 0..'),
        f'scoreboard players operation @s {AGE} = #now owrp_seen',
        f'scoreboard players operation @s {AGE} -= @s {SEEN}',guard(f'score @s {AGE} matches 0..1'),
        setv(R,0),guard(f'items entity @s weapon.mainhand {TOOL}'),
        guard(f'items entity @s weapon.offhand {SHIM}'),
        short(f'score @s {WEAR} matches 0..2','Use normal Stormkeeper service while the shears can still cut.'),
        setv(CHECK,0),f'execute store success score @s {CHECK} run item modify entity @s weapon.offhand {FERN_NS}:consume_one',
        guard(f'score @s {CHECK} matches 1'),f'scoreboard players add @s {WEAR} 3',
        say('One Lockbank Edge Shim spent: +3 Stormkeeper Shears uses. No XP or rank.'))
    new('field/offer','scoreboard players add @s owrp_leaves 0',f'scoreboard players operation @s {SEEN} = #now owrp_seen',
        f'scoreboard players operation @s {LEFT} = @s owrp_leaves',f'scoreboard players enable @s {R}',
        f'execute unless entity @s[tag=owles.intro] run '+say(f'For emergency shears repair, show a shim in offhand. /trigger {R}'),
        'tag @s add owles.intro')
    extension('tick',
        f'execute if score #armed {G} matches 1 as @a[scores={{{R}=1}}] at @s run '+call('field/repair'),
        f'scoreboard players reset * {R}',
        f'execute if score #armed {G} matches 1 in minecraft:overworld positioned 1398.5 67 318.5 as @a[distance=..0.79] at @s if '+call('field/eligible')+' run '+call('field/offer'))
    files['origins-lockbank-edge-shim.json']=json.dumps({
        'schema':'origins/lockbank-edge-shim/1','workshopSha256':WORKSHOP,'claySha256':CLAY_PACK,'stormfernSha256':STORMFERN,
        'needsExistingClayIssuer':True,'needsExistingClayAuthority':True,'recipeCosts':COST,'repairReserve':'Stormfern Wrap Q1',
        'localBlacksmithPracticeCap':PRACTICE_CAP,'xpPerPaidCraft':GAIN_XP,'firstBonus':GAIN_XP,'fieldUses':3,
        'gold':0,'noRefund':True,'noToolIssue':True,'noProgressionUnlock':True,'active':False,'nativePlayed':False,
    },sort_keys=True,separators=(',',':')).encode()+b'\n'
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('workshop','clay','stormfern','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    raw=build(a.workshop.read_bytes(),a.clay.read_bytes(),a.stormfern.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest())


if __name__=='__main__':main()
