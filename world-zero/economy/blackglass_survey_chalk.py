"""Moltres Alchemist Q2 field survey against real shared Blackglass stock (OFF)."""
import argparse
import json
from pathlib import Path

import compose_v8_economy as comp
from ember_scrape_sootcap_cook import NS as COOK, stock
from moltres_rivet_repair_reserve import COPPER, PICK
from stormfern_usable_repair_reserve import bundle, js, need, read

NS='origins_blackglass_survey_chalk'
P='data/'+NS+'/function/'
MINE='origins_canonical_blackglass'
COOK_PIN='32c5fdc6cfa660bdfa5cd84c0b1f81c7e87123f021ad119fdd742a3167531255'
V8_PIN='fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a'
COOK_INFO='origins-ember-scrape-sootcap-cook.json'
FACE={
 'basalt_shoulder':((-1077,99,664),'Basalt Shoulder','polished_tuff'),
 'calcite_rib':((-1032,94,713),'Calcite Rib','polished_tuff'),
 'dry_fan':((-968,91,675),'Dry Fan','tuff'),
}
ITEM='minecraft:paper[max_stack_size=1,custom_data={origins_alchemy:{recipe:"blackglass_survey_chalk",quality:2}}]'
CHALK=ITEM[:-1]+',custom_name=\'{"text":"Blackglass Survey Chalk Q2"}\']'
WINDOW=1200
CAPS=stock(2)
G='owmc_gate'; INPUT='owmc_order'; T='owmc_time'; SEEN='owmc_seen'; LEFT='owmc_left'
AGE='owmc_age'; AT='owmc_context'; DUE='owmc_due'; DUR='owmc_dur'; FIRST='owmc_first'
N='owmc_count'; SLOT='owmc_slot'; OK='owmc_ok'; PAID='owmc_paid'; ALL='owmc_all'
RENDER='owmc_render'; STATE='owmc_state'
SLOTS=tuple([f'hotbar.{i}' for i in range(9)]+[f'inventory.{i}' for i in range(27)])
def call(n):return f'function {NS}:{n}'
def gate(p):return f'execute unless {p} run return 0'
def sc(o,v,who='@s'):return f'score {who} {o} matches {v}'
def setv(o,v):return f'scoreboard players set @s {o} {v}'
def say(t):return 'tellraw @s '+json.dumps({'text':t})
def reject(p,msg):return f'execute unless {p} run return run '+say(msg)
def count(item):return f'execute store result score @s {N} run clear @s {item} 0'
def at(p,r):
    return f'entity @s[x={p[0]+.5},y={p[1]},z={p[2]+.5},distance=..{r}]'


def build(cook_raw,economy):
    peers=read(economy,V8_PIN)
    proof=json.loads(peers['Compatibility-Proof.json'])
    def peer(k):
        name=comp.NAMES[k]
        return read(peers[comp.REVIEW+name],proof['members'][name])
    w=peer('workshop'); mine=peer('blackglass'); shore=peer('cook')
    c=read(cook_raw,COOK_PIN)
    info=json.loads(c[COOK_INFO]); src=info['sources']
    need(src=={'workshop':'d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5',
          'articunoCookCurve':'4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae'},
         'optional Sootcap supplier bindings changed')
    p=f'data/{COOK}/function/'
    need(b'owsc_own = @s owze_id' in c[p+'eligible/cook.mcfunction']
         and CAPS.encode() in c[p+'cook/order/2.mcfunction'] and b'stockPerSuccess' in c[COOK_INFO]
         and info['stockPerSuccess']==1 and info['cookCosts']==[3,3,3] and info['cooldown']==840
         and b'owrp_leaves minecraft.custom:minecraft.leave_game' in w[comp.fern.P+'load.mcfunction'],
         'provider identities or genuine eligibility changed')
    need(b'owcpx_cook_lv' in shore['data/origins_private_shore_pith/function/cook/profession/derive.mcfunction']
         and b'owcpx_alch_xp += @s owcpx_gain' in w[comp.fern.P+'craft_profession/commit/alch.mcfunction'],
         'global profession ABI changed')
    mine_info=json.loads(mine['origins-canonical-blackglass-evidence.json'])
    nodes={n['id']:n for n in mine_info['nodes']}
    need(set(nodes)==set(FACE),'Blackglass exact face inventory changed')
    for k,(xyz,_,floor) in FACE.items():
        need(nodes[k]['standing_feet']==list(xyz) and nodes[k]['standing_floor']=='minecraft:'+floor,
             'unreviewed signed face geometry')
        stock_source=mine[f'data/{MINE}/function/node/{k}.mcfunction']
        need(all(s.encode() in stock_source for s in (f'#{k} owxb_due <= #global owxb_now',
              f'#{k} owxb_lease <= #global owxb_now',f'#{k} owxb_owner matches 1..')),
              'stock/lease clock schema changed')
    src['workshop']=proof['members'][comp.NAMES['workshop']]
    src['articunoCookCurve']=proof['members'][comp.NAMES['cook']]
    c[COOK_INFO]=js(info)
    rebound=bundle(c)
    out={}
    def put(k,*lines):out[P+k+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    out['pack.mcmeta']=js({'pack':{'pack_format':48,'description':'Blackglass Survey Chalk Q2 (OFF)'}})
    for hook in ('load','tick'):
        out[f'data/minecraft/tags/function/{hook}.json']=js({'values':[f'{NS}:{hook}']})
    out[f'data/{NS}/item_modifier/consume_one.json']=js({'function':'minecraft:set_count','count':-1,'add':True})
    objs=(G,T,SEEN,LEFT,AGE,AT,DUE,DUR,FIRST,N,SLOT,OK,PAID,ALL,RENDER,STATE)
    put('load',*(f'scoreboard objectives add {x} dummy' for x in objs),
        f'scoreboard objectives add {INPUT} trigger',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {x}' for x in (INPUT,DUE,PAID,SEEN,AT)))
    deps=(gate(sc('owxb_gate',1,'#armed')),gate(sc('owsc_gate',1,'#armed')),
          gate(sc('owcpx_gate',1,'#armed')),gate(sc('owxw_gate',1,'#moltres')),
          gate(sc('owrp_gate',1,'#moltres')))
    put('operator/arm',*deps,f'scoreboard players set #armed {G} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {x}' for x in (INPUT,DUE,PAID,SEEN,AT)),'return 1')
    put('profile',gate(sc(G,1,'#armed')),*deps,
        gate('dimension minecraft:overworld'),
        gate('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,'
             'scores={owz_realm=3,owrh_rank=1..,owze_id=1..,owxw_r3=4},nbt={DeathTime:0s}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        gate('function origins_canonical_class:eligible/starter_slot_1'),
        gate(sc(T,'0..2147482300','#local')),'return 1')
    put('bench',gate(call('profile')),gate('function '+COOK+':eligible/cook'),'return 1')
    for k,(pnt,_,floor) in FACE.items():
        put('stand/'+k,gate(at(pnt,.65)),gate('entity @s[nbt={OnGround:1b}]'),
            gate(f'function {MINE}:ore/{k}'),gate('items entity @s weapon.mainhand '+PICK),'return 1')
    put('region',*(f'execute if {at(pnt,82)} run return 1' for pnt,_,_ in FACE.values()),'return 0')
    put('fresh',gate(sc(SEEN,'0..')),gate(f'score @s {LEFT} = @s owrp_leaves'),
        f'scoreboard players operation @s {AGE} = #local {T}',f'scoreboard players operation @s {AGE} -= @s {SEEN}',
        gate(sc(AGE,'0..1')),'return 1')
    for label,num,txt in (('craft',1,'Blackglass Survey Chalk: one Q2 Sootcap + one Q1 Copper; keep your cooking and repair reserve.'),
                          ('use',2,'Hold Chalk in offhand and your issued Ashford Pick in main hand.')):
        offer=[{'text':txt+' '},{'text':'[Prepare]' if num==1 else '[Survey 60s]','color':'aqua',
               'clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {num}'}}]
        put('offer/'+label,setv(AT,num),'scoreboard players add @s owrp_leaves 0',
            f'scoreboard players operation @s {SEEN} = #local {T}',
            f'scoreboard players operation @s {LEFT} = @s owrp_leaves',
            f'scoreboard players enable @s {INPUT}',
            f'execute unless entity @s[tag=owmc.offer] run tellraw @s '+json.dumps(offer),'tag @s add owmc.offer')
    def click(n):
        return (gate(call('fresh')),gate(sc(AT,n)),gate(sc(INPUT,n)),setv(INPUT,0))
    craft=[gate(call('bench')),*click(1),setv(PAID,0),setv(SLOT,0),setv(OK,0),
           count(CAPS),reject(sc(N,'4..'),'Retain three genuine Q2 Sootcap for Cook.'),
           count(COPPER[1]),reject(sc(N,'1..'),'Need one genuine Q1 Blackglass Copper.'),
           f'scoreboard players operation @s {ALL} = @s {N}']
    for g in (2,3):
        craft += [count(COPPER[g]),f'scoreboard players operation @s {ALL} += @s {N}']
    craft += [reject(sc(ALL,'4..'),'Retain three genuine Blackglass Copper for Cistern maintenance.'),
              *(f'execute if {sc(SLOT,0)} unless items entity @s {slot} * run '+setv(SLOT,i)
                for i,slot in enumerate(SLOTS,1)),
              reject(sc(SLOT,'1..36'),'Clear one main slot. No material spent.')]
    for item in (CAPS,COPPER[1]):
        craft += [setv(N,0),f'execute store result score @s {N} run clear @s {item} 1',gate(sc(N,1))]
    put('craft',*craft,setv(PAID,1),call('deliver'),gate(sc(OK,1)),
        say('Blackglass Survey Chalk prepared. Repair and cooking reserves unchanged.'),call('xp'))
    put('deliver',gate(sc(PAID,1)),setv(PAID,0),setv(OK,0),
        *(f'execute if {sc(SLOT,i)} unless items entity @s {slot} * store success score @s {OK} '
            f'run item replace entity @s {slot} with {CHALK} 1' for i,slot in enumerate(SLOTS,1)))
    put('xp',gate(sc(OK,1)),setv(OK,0),gate(call('bench')),'scoreboard players add @s owcpx_alch_xp 0',
        gate(sc('owcpx_alch_xp','0..576')),f'scoreboard players add @s {FIRST} 0',gate(sc(FIRST,'0..1')),
        setv('owcpx_gain',8),f'execute if {sc(FIRST,0)} run scoreboard players add @s owcpx_gain 8',setv(FIRST,1),
        'return run function origins_professions:craft_profession/commit/alch')
    put('valid_stand',*(f'execute if {call("stand/"+k)} run return 1' for k in FACE),'return 0')
    put('start',gate(call('profile')),*click(2),gate(call('valid_stand')),call('pay'))
    put('pay',gate(call('profile')),gate(call('valid_stand')),gate('items entity @s weapon.offhand '+ITEM),
        f'execute if score @s {DUE} > #local {T} run return 0',setv(OK,0),
        f'execute store success score @s {OK} run item modify entity @s weapon.offhand {NS}:consume_one',
        gate(sc(OK,1)),'execute if items entity @s weapon.offhand * run return 0',
        f'scoreboard players operation @s {DUE} = #local {T}',f'scoreboard players add @s {DUE} {WINDOW}',
        f'scoreboard players operation @s {DUR} = @s owrp_leaves',call('report'),
        say('Private survey active for 60 seconds inside Blackglass. No claim reserved.'))
    for k,(_,name,_) in FACE.items():
        put('read/'+k,setv(STATE,0),gate(f'function {MINE}:ore/{k}'),
            gate(sc('owxb_due','0..','#'+k)),gate(sc('owxb_owner','0..','#'+k)),
            f'execute if score #{k} owxb_due > #local {T} run return run '+setv(STATE,2),
            f'execute if {sc("owxb_owner","1..","#"+k)} unless {sc("owxb_lease","0..","#"+k)} run return 0',
            f'execute if {sc("owxb_owner","1..","#"+k)} if score #{k} owxb_lease > #local {T} run return run '+setv(STATE,3),
            setv(STATE,1))
    def clear():
        return ('tag @s remove owmc.offer',f'scoreboard players reset @s {AT}')
    put('show',gate(call('profile')),gate(call('region')),gate(f'score @s {DUR} = @s owrp_leaves'),
        gate(f'score @s {DUE} > #local {T}'),gate(f'score @s {RENDER} <= #local {T}'),
        'return run '+call('report'))
    # Private action-bar, non-flashing updates only once every two seconds.
    report=[f'scoreboard players operation @s {RENDER} = #local {T}',f'scoreboard players add @s {RENDER} 40']
    for i,(k,(_,name,_)) in enumerate(FACE.items(),1):
        # Use a text component that exposes only 0/1/2/3; the adjacent legend
        # describes what each state means, never the owner identity.
        obj=f'owmc_face{i}'
        out[P+'load.mcfunction']+=f'scoreboard objectives add {obj} dummy\n'.encode()
        report.extend((call('read/'+k),f'scoreboard players operation @s {obj} = @s {STATE}'))
    msg=[{'text':'Blackglass  '}]
    for i,(_,name,_) in enumerate(FACE.values(),1):
        msg.extend(({'text':name+' '},{'score':{'name':'@s','objective':f'owmc_face{i}'}},{'text':'  '}))
    msg.append({'text':'0 unseen · 1 ready · 2 resting · 3 held'})
    report.append('title @s actionbar '+json.dumps(msg))
    put('report',*report)
    put('client',gate(call('profile')),
        f'execute if {sc(INPUT,1)} run '+call('craft'),f'execute if {sc(INPUT,2)} run '+call('start'),
        setv(INPUT,0),call('show'),f'execute if {call("bench")} run return run '+call('offer/craft'),
        *(f'execute if {call("stand/"+k)} run return run {call("offer/use")}' for k in FACE),
        *clear())
    put('tick',f'execute store result score #local {T} run time query gametime',
        f'execute unless {sc(G,1,"#armed")} run return 0',
        f'execute as @a at @s unless {call("profile")} run '+call('clear'),
        f'execute as @a at @s if {call("profile")} run '+call('client'))
    put('clear',setv(INPUT,0),f'scoreboard players reset @s {DUE}',*clear())
    out['origins-blackglass-survey-chalk.json']=js({
        'schema':'origins/blackglass-survey-chalk/1','active':False,'economyPeerSha256':V8_PIN,
        'blackglassPeerSha256':proof['members'][comp.NAMES['blackglass']],
        'sootcapPeerSha256':comp.sha(rebound),'sourceSootcapSha256':COOK_PIN,'durationTicks':WINDOW,
        'paidAlchemistXp':8,'firstBonus':8,'reserveQ2Sootcap':3,'reserveAllGradeCopper':3,
        'costQ2Sootcap':1,'costQ1BlackglassCopper':1,'writesFaceStock':False,'newSpawnOrCombat':False,
        'effectsOrCurrency':False,'livenessIsNotAClaim':True})
    return bundle(out),rebound


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('sootcap','economy','chalk','peer'):p.add_argument(k,type=Path)
    a=p.parse_args()
    for path,out in zip((a.chalk,a.peer),build(a.sootcap.read_bytes(),a.economy.read_bytes()),strict=True):
        with path.open('xb') as fp:fp.write(out)
        print(comp.sha(out),path)

if __name__=='__main__':main()
