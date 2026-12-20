"""Independent OFF Articuno Alchemist order; no new stock, Fishing, or Workshop edits."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_frostpine import TIMBER as MATERIAL
from crafting_profession_levels import CURVE,G as XP_GATE,GAIN
from shore_pith_trial import NS as SHORE_NS,STOCK,SLOTS,STANCES

NS='origins_private_lantern_salve'
P='data/'+NS+'/function/'
WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
SHORE='4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae'
FROSTPINE='9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76'
G='owml_gate'; INPUT='owml_order'; SEEN='owml_seen'; LEAVE='owml_leave'; CONTEXT='owml_context'
NOW='owml_now'; AGE='owml_age'; COUNT='owml_count'; TOTAL='owml_total'; SLOT='owml_slot'
PAID='owml_paid'; DONE='owml_done'; OK='owml_ok'; FIRST='owml_first'; CD='owml_cd'; PRACTICE='owrp_1_alch'
DURATION=18; COOLDOWN=1200; WEIGHT=6; PRACTICE_CAP=3
TRIM='minecraft:paper[max_stack_size=1,custom_data={origins_alchemy:{recipe:"meltwater_lantern_salve",quality:1}}]'
SALVE=TRIM[:-1]+',custom_name=\'{"text":"Meltwater Lantern Salve Q1"}\']'
TIMBER={q:f'minecraft:stick[custom_model_data=423211,custom_data={{stillwing:{{timber:1b,quality:{q}}}}}]' for q in (1,2,3)}
ISSUED='@s[type=minecraft:player,gamemode=adventure,scores={owz_realm=1,owz_entry_safe=..0,owze_id=1..},nbt={OnGround:1b,DeathTime:0s}]'
COURT='entity @s[x=-1175.5,y=116,z=-501.5,distance=..1.25]'


def need(ok,why):
    if not ok:raise ValueError(why)


def read(raw,pin):
    need(sha256(raw).hexdigest()==pin,'exact OFF dependency required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'duplicate dependency member')
        return {k:z.read(k) for k in z.namelist()}


def guard(x):return f'execute unless {x} run return 0'
def say(x):return 'tellraw @s '+json.dumps({'text':x},ensure_ascii=False)
def reject(x,msg):return f'execute unless {x} run return run '+say(msg)
def setv(x,n):return f'scoreboard players set @s {x} {n}'
def call(k):return f'function {NS}:{k}'
def count(mat):return f'execute store result score @s {COUNT} run clear @s {mat} 0'


def build(workshop,shore,frostpine):
    w=read(workshop,WORKSHOP);s=read(shore,SHORE);f=read(frostpine,FROSTPINE)
    proof=json.loads(s['origins-shore-pith-proof.json'])
    need(tuple(map(tuple,proof['wet']['bank_stances']))==STANCES and proof['court']['anchor']==[-1176,116,-502]
         and proof['authority']=='private proposed plant, not fishing','unreviewed shore/court geometry')
    source=s[f'data/{SHORE_NS}/function/cook/eligible.mcfunction']
    need(COURT.encode() in source and b'owxsh_observed = @s owze_id' in source
         and f'clear @s {STOCK} 2'.encode() in s[f'data/{SHORE_NS}/function/cook/order.mcfunction'],
         'approved exact Pith and Cook path changed')
    for q in (1,2,3):
        need(MATERIAL[q].encode() in f[f'data/origins_canonical_frostpine/function/deliver/{q}.mcfunction'],
             'exact timber issuer changed')
    need(f'owcpx_alch_xp += @s {GAIN}'.encode() in w['data/origins_professions/function/craft_profession/commit/alch.mcfunction'],
         'exact shared Alchemist award ABI changed')
    out={}
    def put(k,*lines):
        key=P+k+'.mcfunction';need(key not in out,'function collision')
        out[key]='\n'.join(lines)+'\n'
    def write(k,j):out[k]=json.dumps(j,sort_keys=True,separators=(',',':'))+'\n'
    score=lambda o,n:f'score @s {o} matches {n}'
    paid_profile=(
        guard('dimension minecraft:overworld'),guard(f'score #armed {G} matches 1'),
        guard('score #armed owca_gate matches 1'),guard('score #armed owpa_gate matches 1'),
        guard('score #armed owxsh_gate matches 1'),guard('entity '+ISSUED),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',guard(f'function {SHORE_NS}:profile'),
        guard('score @s owxsh_observed = @s owze_id'))
    put('load',*(f'scoreboard objectives add {o} dummy' for o in (G,SEEN,LEAVE,CONTEXT,NOW,AGE,COUNT,TOTAL,SLOT,PAID,DONE,OK,FIRST,CD)),
        f'scoreboard objectives add {INPUT} trigger',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {o}' for o in (INPUT,SEEN,CONTEXT,PAID,DONE)))
    put('operator/arm',guard('dimension minecraft:overworld'),guard('score #armed owca_gate matches 1'),
        guard('score #articuno owrp_gate matches 1'),guard('score #armed owxsh_gate matches 1'),
        f'scoreboard players set #armed {G} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {o}' for o in (INPUT,SEEN,CONTEXT,PAID,DONE)),'return 1')
    put('eligible/bench',*paid_profile,guard('score #articuno owrp_gate matches 1'),guard(COURT),
        guard('function origins_canonical_arrival:pad/articuno'),'return 1')
    def at(p):
        x,y,z=p
        return f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.75]'
    put('eligible/bank',*paid_profile,guard(f'function {SHORE_NS}:plants'),
        *(f'execute if {at(p)} run return 1' for p in STANCES),'return 0')
    put('fresh',guard(score(SEEN,'0..')),guard(f'score @s {LEAVE} = @s owrp_leaves'),
        f'scoreboard players operation @s {AGE} = #now {NOW}',f'scoreboard players operation @s {AGE} -= @s {SEEN}',
        guard(score(AGE,'0..1')),'return 1')
    for tag,num,line in (
        ('bench',1,'Meltwater Lantern Salve: one Pith and one Timber, keep two of each.'),
        ('bank',2,'Hold the salve in offhand. Brief Night Vision; only at this dry bank.')):
        data=[{'text':line+' '},{'text':'[Prepare]' if num==1 else '[Apply]','color':'aqua',
                                'clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {num}'}}]
        put('offer/'+tag,'scoreboard players add @s owrp_leaves 0',
            f'scoreboard players operation @s {SEEN} = #now {NOW}',
            f'scoreboard players operation @s {LEAVE} = @s owrp_leaves',setv(CONTEXT,num),
            f'scoreboard players enable @s {INPUT}',
            f'execute unless entity @s[tag=owml.{tag}] run tellraw @s '+json.dumps(data,ensure_ascii=False),
            f'tag @s add owml.{tag}')
    def click(site,n):
        return (guard(call('fresh')),guard(call('eligible/'+site)),guard(score(CONTEXT,n)),guard(score(INPUT,n)),setv(INPUT,0))
    order=[*click('bench',1),setv(TOTAL,0),setv(SLOT,0),setv(OK,0),setv(PAID,0),setv(DONE,0),
           count(STOCK),reject(score(COUNT,'3..'),'Bring three genuine Q1 Pith; two stay for Cook.'),
           count(TIMBER[1]),reject(score(COUNT,'1..'),'Bring genuine Q1 Timber for the binder.'),
           f'scoreboard players operation @s {TOTAL} = @s {COUNT}']
    for q in (2,3):
        order.extend((count(TIMBER[q]),f'scoreboard players operation @s {TOTAL} += @s {COUNT}'))
    order.append(reject(score(TOTAL,'3..'),'Keep two genuine Timber of any quality for normal repairs.'))
    order.extend(f'execute if score @s {SLOT} matches 0 unless items entity @s {slot} * run '+setv(SLOT,k)
                 for k,slot in enumerate(SLOTS,1))
    order.append(reject(score(SLOT,'1..36'),'Free a main inventory slot. Nothing spent.'))
    for mat in (STOCK,TIMBER[1]):
        order.extend((setv(COUNT,0),f'execute store result score @s {COUNT} run clear @s {mat} 1',
                      reject(score(COUNT,1),'Exact payment unconfirmed: no salve or XP issued.')))
    order.extend((setv(PAID,1),call('deliver'),guard(score(OK,1)),call('paid'),
                  say('Meltwater Lantern Salve prepared. Cook and repair reserves were not spent.')))
    put('craft',*order)
    put('deliver',guard(score(PAID,1)),setv(PAID,0),setv(DONE,0),setv(OK,0),
        *(f'execute if score @s {SLOT} matches {k} unless items entity @s {slot} * '
          f'store success score @s {OK} run item replace entity @s {slot} with {SALVE} 1'
          for k,slot in enumerate(SLOTS,1)),setv(SLOT,0),
        f'execute if score @s {OK} matches 1 run '+setv(DONE,1))
    put('paid',guard(score(DONE,1)),setv(DONE,0),guard(score(OK,1)),setv(OK,0),
        guard(call('eligible/bench')),f'scoreboard players add @s {PRACTICE} 0',
        f'execute if score @s {PRACTICE} matches 0..{PRACTICE_CAP-1} run scoreboard players add @s {PRACTICE} 1',
        guard(f'score #armed {XP_GATE} matches 1'),f'scoreboard players add @s {FIRST} 0',guard(score(FIRST,'0..1')),
        'scoreboard players add @s owcpx_alch_xp 0',guard(score('owcpx_alch_xp',f'0..{CURVE[-1]}')),setv(GAIN,WEIGHT),
        f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} {WEIGHT}',setv(FIRST,1),
        'return run function origins_professions:craft_profession/commit/alch')
    put('apply',*click('bank',2),guard(f'items entity @s weapon.offhand {TRIM}'),
        f'scoreboard players add @s {CD} 0',reject(score(CD,0),'Let the salve rest before applying another.'),
        'execute if data entity @s active_effects[{id:"minecraft:night_vision"}] run return 0',
        setv(OK,0),f'execute store success score @s {OK} run item modify entity @s weapon.offhand {NS}:consume_one',
        guard(score(OK,1)),setv(OK,0),setv(CD,COOLDOWN),
        f'effect give @s minecraft:night_vision {DURATION} 0 true',
        say('Meltwater Lantern Salve applied. It does not grant water breathing.'))
    put('tick',f'execute store result score #now {NOW} run time query gametime',
        f'scoreboard players remove @a[scores={{{CD}=1..}}] {CD} 1',
        f'execute if score #armed {G} matches 1 as @a[scores={{{INPUT}=1}}] at @s run '+call('craft'),
        f'execute if score #armed {G} matches 1 as @a[scores={{{INPUT}=2}}] at @s run '+call('apply'),
        f'scoreboard players reset * {INPUT}',
        *(f'execute if score #armed {G} matches 1 in minecraft:overworld positioned {pos} '
          f'as @a[distance=..{r}] at @s if {call("eligible/"+key)} run {call("offer/"+key)}'
          for key,pos,r in [('bench','-1175.5 116 -501.5','1.25'),*[
              ('bank',f'{x+.5} {y} {z+.5}','0.75') for x,y,z in STANCES]]))
    write('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS Articuno Meltwater Lantern Salve (OFF)'}})
    for hook in ('load','tick'):write(f'data/minecraft/tags/function/{hook}.json',{'values':[f'{NS}:{hook}']})
    write(f'data/{NS}/item_modifier/consume_one.json',
          [{'function':'minecraft:set_count','count':-1,'add':True}])
    write('origins-meltwater-lantern-salve.json',{'schema':'origins/meltwater-lantern-salve/1','active':False,'nativePlayed':False,
        'shoreSha256':SHORE,'frostpineSha256':FROSTPINE,'workshopSha256':WORKSHOP,'bankStances':STANCES,
        'protectedPith':2,'protectedTimber':2,'paidXp':WEIGHT,'firstXpBonus':WEIGHT,'localPracticeCap':PRACTICE_CAP,
        'nightVisionSeconds':DURATION,'activePlayerCooldownTicks':COOLDOWN,'fishingAward':False,
        'gold':0,'noAutoRefund':True,'noRepairsOrTools':True,'noClassOrRecipeUnlocks':True})
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for k,v in sorted(out.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v.encode(),ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('workshop','shore','frostpine','out'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();body=build(a.workshop.read_bytes(),a.shore.read_bytes(),a.frostpine.read_bytes())
    with a.out.open('xb') as f:f.write(body)
    print(sha256(body).hexdigest())


if __name__=='__main__':main()
