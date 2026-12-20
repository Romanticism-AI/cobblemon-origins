"""One OFF edible candidate node on signed Rushwater and its separate Stormlee Cook chain."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_stormfern import MASK,JOB,GROUND,ANCHORS,at,walk
from canonical_tool_issue import SLOTS
from crafting_profession_levels import CURVE,G as XP_GATE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from sparse_world import bounded_read,parse_masks,parse_job,strict

NS='origins_private_rushwater_cook'; B='data/'+NS+'/function/'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
HUNT='2ac6a61a4056792a9dcde105408b1af57e83090aeb716f6dbc3d3830e6b2d81a'
WET='1700f95df1713cfdafbbb21ca46fef4c21887567b06d4dae983622a3fa3afc5d'
REGION='e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd'
WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
SHORE='4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae'
HOST=(945,69,596); STAND=(946,69,596); BED=at(HOST,-1); SOIL=at(HOST,-2)
CENTER=(945.80,69,596.5); COURT='672.5 79 290.5'
COOLDOWN=700; LEASE=80
G='owrc_gate'; INPUT='owrc_order'; NOW='owrc_now'; HIT='owrc_hit'; DELTA='owrc_dt'
OWNER='owrc_owner'; LEFT='owrc_left'; DUE='owrc_lease'; WAIT='owrc_wait'; LAST='owrc_last'
WITNESS='owrc_own'; MARKS='owrc_marks'; SLOT='owrc_slot'; COUNT='owrc_count'; OK='owrc_ok'
PAID='owrc_paid'; RECEIPT='owrc_receipt'; SEEN='owrc_seen'; ROOM='owrc_wleave'; FIRST='owrc_first'
PRACTICE='owrp_2_cook'; XP='owcpx_cook_xp'; LV='owcpx_cook_lv'; GAIN='owrc_gain'
THING='owrc.siltbud'; SEL=f'@e[type=minecraft:interaction,tag={THING},distance=..0.14]'
PROFILE='@s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,nbt={OnGround:1b,DeathTime:0s},scores={owz_realm=2,owz_entry_safe=..0,owze_id=1..}]'
CRAFT_CAP=3
NUTRITION={1:(2,'0.4f'),2:(3,'0.6f')}


def need(ok,why):
    if not ok:raise ValueError(why)


def pos(t):return ' '.join(map(str,t))
def sha(raw):return sha256(raw).hexdigest()
def guard(x):return f'execute unless {x} run return 0'
def call(x):return f'function {NS}:{x}'
def say(s):return 'tellraw @s '+json.dumps({'text':s},ensure_ascii=False)
def setv(o,n,who='@s'):return f'scoreboard players set {who} {o} {n}'
def score(o,r,who='@s'):return f'score {who} {o} matches {r}'
def opp(a,x,sign,b,y):return f'scoreboard players operation {a} {x} {sign} {b} {y}'


def stock(q):
    return f'minecraft:fern[custom_data={{origins_rushwater:{{siltbud:1b,quality:{q}}}}},!minecraft:custom_model_data]'


def plant(q):
    return f'minecraft:fern[custom_data={{origins_rushwater:{{siltbud:1b,quality:{q}}}}},custom_name=\'{json.dumps({"text":f"Rushwater Siltbud Q{q}"})}\']'


def food(q):
    n,s=NUTRITION[q]
    return f'minecraft:bread[custom_data={{origins_rushwater:{{ration:1b,quality:{q}}}}},custom_name=\'{json.dumps({"text":f"Rushwater Trail Ration Q{q}"})}\',food={{nutrition:{n},saturation:{s},can_always_eat:0b,eat_seconds:1.6f}}]'


def pinned(raw,pin):
    need(sha(raw)==pin,'expected exact reviewed source')
    return raw


def bind(root,archive):
    raw=pinned(bounded_read(root/'continent/Continental-Masks.json.gz'),MASK)
    job=pinned(bounded_read(root/'hunts/Rushwater-Flats-Sparse-Job.json'),JOB)
    proof=strict(pinned((root/'hunts/Rushwater-Flats-Hunt-Proof.json').read_bytes(),HUNT))
    water=strict(pinned((root/'hunts/Rushwater-Flats-Retained-Water-Preview.json').read_bytes(),WET))
    ident,chunks=parse_job(strict(job),MASK,parse_masks(strict(raw)))
    need(ident=='rushwater_flats' and all(c.realm=='zapdos' for c in chunks),'wrong authored habitat')
    states={(c.cx*16+x,y,c.cz*16+z):b.removeprefix('minecraft:')
              for c in chunks for (x,y,z),b in c.cells.items()}
    footprint={BED:'moss_block',HOST:'fern'}
    preview={tuple(p):'water' for p in water['source_cells']}
    expected={SOIL:'clay',BED:'air',HOST:'air',at(HOST,1):'air',
              at(STAND,-1):'clay',STAND:'air',at(STAND,1):'air'}
    need(not footprint.keys()&(states.keys()|preview.keys()) and all(states.get(k,'air')==v for k,v in expected.items()),
         'candidate reads or replaces an old filled voxel')
    need(states[SOIL] in GROUND and states[at(STAND,-1)] in GROUND and
         abs(HOST[0]-STAND[0])+abs(HOST[2]-STAND[2])==1,'invalid plant approach')
    with ZipFile(BytesIO(pinned(archive,GEOMETRY))) as z:
        native=pinned(z.read('region/r.1.1.mca'),REGION)
    content=records(native)
    for p,v in expected.items():
        x,y,z=p;cx,cz=x//16,z//16
        vox=parse_chunk(payload(content[cx%32+32*(cz%32)]),cx,cz,wetland_plants=True,persistent_spruce=True,
                        extra_dry={'moss_block'})
        need(vox.get((x%16,y,z%16),'minecraft:air')=='minecraft:'+v,'native retained footprint changed')
    old=tuple(tuple(proof[k]) for k in ('entry','retreat','habitat_center'))+tuple(a[2] for a in ANCHORS)
    routes=[]
    for wet in (False,True):
        stage=states|preview if wet else states
        for a in (*old,STAND):
            p=walk(stage,a);q=walk(stage|footprint,a)
            need(all(p.get(t) is not None and p[t]==q.get(t) for t in (*old,STAND)),
                 'candidate alters a signed wayfinding or plant approach')
            routes.append([a,*[q[t] for t in (*old,STAND)]])
    return {'expected':[(p,v) for p,v in expected.items()],'footprint':[(p,v) for p,v in footprint.items()],
            'plantStand':STAND,'routesUnchangedDryAndPreview':routes,'nearestOfflineWaterTaxicab':6,
            'signedEntrySteps':45,'signedRetreatSteps':29,'nativeSourceSha256':GEOMETRY,'nativeRegionSha256':REGION}


def files(raw,pin):
    with ZipFile(BytesIO(pinned(raw,pin))) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'duplicate dependency member')
        return {k:z.read(k) for k in z.namelist()}


def compile_pack(evidence,workshop,shore):
    wp=files(workshop,WORKSHOP);sh=files(shore,SHORE)
    need(b'owrp_leaves minecraft.custom:minecraft.leave_game' in wp['data/origins_professions/function/load.mcfunction']
         and b'owcpx_cook_lv' in sh['data/origins_private_shore_pith/function/cook/profession/derive.mcfunction'],
         'shared freshness or Cook leveling ABI changed')
    out={}
    def put(k,*rows):
        key=B+k+'.mcfunction';need(key not in out,'function collision')
        out[key]='\n'.join(rows)+'\n'
    def write(k,v):out[k]=json.dumps(v,sort_keys=True,separators=(',',':'))+'\n'
    gate=guard(score(G,1,'#armed'))
    at_site=f'execute in minecraft:overworld positioned {pos(CENTER)} '
    loaded=tuple(guard('loaded '+pos(p)) for p,_ in evidence['expected'])
    shape=tuple((p,v) for p,v in evidence['expected'] if p not in (BED,HOST))
    shape_checks=tuple(guard(f'block {pos(p)} minecraft:{v}') for p,v in shape)
    known=tuple(o for o in (G,NOW,HIT,DELTA,OWNER,LEFT,DUE,WAIT,LAST,WITNESS,MARKS,SLOT,COUNT,OK,PAID,
                            RECEIPT,SEEN,ROOM,FIRST,GAIN))
    put('load',*(f'scoreboard objectives add {k} dummy' for k in known),
        f'scoreboard objectives add {INPUT} trigger',setv(G,0,'#armed'),
        f'scoreboard players add #site {WAIT} 0',
        *(f'scoreboard players reset * {k}' for k in (INPUT,SEEN,PAID,RECEIPT)),
        at_site+'run kill '+SEL,call('node/release'))
    put('operator/disarm',setv(G,0,'#armed'),at_site+'run kill '+SEL,
        f'scoreboard players reset * {INPUT}',call('node/release'),'return 1')
    deps=tuple(guard(score(k,1,'#armed')) for k in ('owca_gate','owpa_gate','owxt_gate'))
    put('operator/plant','execute if entity @a run return 0',guard(score(G,0,'#armed')),
        guard('dimension minecraft:overworld'),*deps,*loaded,*shape_checks,
        *(f'execute unless block {pos(p)} minecraft:air unless block {pos(p)} minecraft:{v} run return 0'
          for p,v in evidence['footprint']),
        *(f'execute positioned {pos(p)} if entity @e[dx=0,dy=1,dz=0] run return 0' for p,_ in evidence['footprint']),
        *(f'execute if block {pos(p)} minecraft:air run setblock {pos(p)} minecraft:{v} keep'
          for p,v in evidence['footprint']),f'return run {call("shape")}')
    put('shape',guard('dimension minecraft:overworld'),*loaded,*shape_checks,
        *(guard(f'block {pos(p)} minecraft:{v}') for p,v in evidence['footprint']),'return 1')
    put('operator/arm',*deps,guard(call('shape')),setv(G,1,'#armed'),'return 1')
    put('eligible',gate,*deps,guard('dimension minecraft:overworld'),guard('entity '+PROFILE),
        'execute if entity @s[nbt={Health:0.0f}] run return 0','return 1')
    put('eligible/node',guard(call('eligible')),guard(call('shape')),
        guard('entity @s[x=946.5,y=69,z=596.5,distance=..0.76]'),
        'execute if items entity @s weapon.mainhand * run return 0','return 1')
    put('node/release',*(setv(o,0,'#site') for o in (OWNER,LEFT,DUE,LAST)))
    first=(opp('#site',OWNER,'=','@s','owze_id'),opp('#site',LEFT,'=','@s','owrp_leaves'),
           opp('#site',LAST,'=','#now',NOW),setv(DUE,LEASE,'#site'))
    put('node/take',guard(call('eligible/node')),guard(score(WAIT,0,'#site')),guard(score(MARKS,1,'#site')),
        'scoreboard players add @s owrp_leaves 0',
        f'execute if score #site {OWNER} matches 1.. if score #site {OWNER} = @s owze_id unless score #site {LEFT} = @s owrp_leaves run '+call('node/release'),
        f'execute if score #site {OWNER} matches 0 run return run '+call('node/first'),
        guard('score #site '+OWNER+' = @s owze_id'),guard('score #site '+LEFT+' = @s owrp_leaves'),
        opp('@s',DELTA,'=','#now',NOW),opp('@s',DELTA,'-=','#site',LAST),
        guard(score(DELTA,'6..')),setv(OK,0),
        f'execute if score @s {DELTA} matches 8..14 run '+call('node/deliver/2'),
        f'execute unless score @s {DELTA} matches 8..14 run '+call('node/deliver/1'),
        f'execute unless score @s {OK} matches 1 run return run '+say('Free one slot. No Siltbud or stock spent.'),
        opp('@s',WITNESS,'=','@s','owze_id'),setv(WAIT,COOLDOWN,'#site'),call('node/release'),
        say('One genuine Rushwater Siltbud gathered. Two of one quality cook a ration at Stormlee.'))
    put('node/first',*first,say('Siltbud claimed. Harvest again when the sparks appear for Q2.'),'return 1')
    for q in (1,2):
        put(f'node/deliver/{q}',*(f'execute if score @s {OK} matches 0 unless items entity @s {slot} * '
            f'store success score @s {OK} run item replace entity @s {slot} with {plant(q)} 1' for slot in SLOTS))
    put('node/read',setv(HIT,-1,'#hit'),
        f'execute if data entity @s attack.timestamp store result score #hit {HIT} run data get entity @s attack.timestamp 1',
        opp('#hit',DELTA,'=','#now',NOW),opp('#hit',DELTA,'-=','#hit',HIT),
        f'execute if data entity @s attack if score #hit {DELTA} matches 0..1 on attacker at @s run '+call('node/take'),
        'execute if data entity @s attack run data remove entity @s attack')
    put('node/tick',
        f'execute unless function {NS}:shape run kill {SEL}',
        f'execute if function {NS}:shape if entity @a[distance=..12,gamemode=adventure,scores={{owz_realm=2}}] unless entity {SEL} '
        'run summon minecraft:interaction ~ ~ ~ {width:0.52f,height:0.9f,response:1b,Tags:["'+THING+'"]}',
        setv(MARKS,0,'#site'),f'execute as {SEL} run scoreboard players add #site {MARKS} 1',
        f'execute unless score #site {MARKS} matches 1 as {SEL} if data entity @s attack run data remove entity @s attack',
        guard(score(MARKS,1,'#site')),guard(call('shape')),
        opp('#phase',DELTA,'=','#now',NOW),opp('#phase',DELTA,'%=','#twenty',COUNT),
        f'execute if score #phase {DELTA} matches 0 if score #site {WAIT} matches 0 '
        'run particle minecraft:happy_villager ~ ~0.35 ~ 0.12 0.12 0.12 0 1 normal @a[distance=..8]',
        f'execute if score #phase {DELTA} matches 0 if score #site {WAIT} matches 1.. '
        'run particle minecraft:smoke ~ ~0.35 ~ 0.12 0.12 0.12 0 1 normal @a[distance=..8]',
        opp('#quality',DELTA,'=','#now',NOW),opp('#quality',DELTA,'-=','#site',LAST),
        f'execute if score #site {OWNER} matches 1.. if score #quality {DELTA} matches 8..14 '
        'run particle minecraft:crit ~ ~0.4 ~ 0.08 0.08 0.08 0 1 normal @a[distance=..7]',
        f'execute as {SEL} run {call("node/read")}')
    put('eligible/cook',guard(call('eligible')),guard(score('owrp_gate',1,'#zapdos')),
        guard('score @s '+WITNESS+' = @s owze_id'),guard('entity @s[x=672.5,y=79,z=290.5,distance=..1.25]'),
        guard('function origins_professions:court/zapdos'),'return 1')
    put('cook/offer','scoreboard players add @s owrp_leaves 0',opp('@s',SEEN,'=','#now',NOW),
        opp('@s',ROOM,'=','@s','owrp_leaves'),f'scoreboard players enable @s {INPUT}',
        f'execute unless entity @s[tag=owrc.menu] run tellraw @s '+json.dumps([
            {'text':'Rushwater Cook: spend 2 genuine buds of the same quality. '},
            *[{'text':f'[Q{q} ration] ','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {q}'}} for q in (1,2)]]),
        'tag @s add owrc.menu')
    for q in (1,2):
        put(f'cook/order/{q}',guard(score(INPUT,q)),setv(INPUT,0),guard(call('eligible/cook')),
            guard('score @s '+ROOM+' = @s owrp_leaves'),guard(score(SEEN,'0..')),
            opp('@s',DELTA,'=','#now',NOW),opp('@s',DELTA,'-=','@s',SEEN),guard(score(DELTA,'0..1')),
            setv(COUNT,0),setv(SLOT,0),setv(PAID,0),setv(RECEIPT,0),setv(OK,0),
            f'execute store result score @s {COUNT} run clear @s {stock(q)} 0',
            f'execute unless score @s {COUNT} matches 2.. run return run '+say('Need two authentic Siltbud of the selected quality.'),
            *(f'execute if score @s {SLOT} matches 0 unless items entity @s {slot} * run '+setv(SLOT,k)
              for k,slot in enumerate(SLOTS,1)),
            guard(score(SLOT,'1..36')),setv(COUNT,0),
            f'execute store result score @s {COUNT} run clear @s {stock(q)} 2',guard(score(COUNT,2)),
            setv(PAID,q),call(f'cook/deliver/{q}'),guard(score(OK,1)),setv(RECEIPT,q),call(f'cook/award/{q}'),
            say(f'Paid Q{q} Rushwater Trail Ration delivered. Eat it when hungry.'))
        put(f'cook/deliver/{q}',guard(score(PAID,q)),setv(PAID,0),setv(OK,0),
            *(f'execute if score @s {SLOT} matches {k} unless items entity @s {slot} * '
              f'store success score @s {OK} run item replace entity @s {slot} with {food(q)} 1'
              for k,slot in enumerate(SLOTS,1)),setv(SLOT,0))
        put(f'cook/award/{q}',guard(score(RECEIPT,q)),setv(RECEIPT,0),guard(score(OK,1)),setv(OK,0),
            guard(call('eligible/cook')),f'scoreboard players add @s {PRACTICE} 0',
            f'execute if score @s {PRACTICE} matches 0..{CRAFT_CAP-1} run scoreboard players add @s {PRACTICE} 1',
            guard(score(XP_GATE,1,'#armed')),f'scoreboard players add @s {FIRST} 0',guard(score(FIRST,'0..1')),
            f'scoreboard players add @s {XP} 0',guard(score(XP,f'0..{CURVE[-1]}')),setv(GAIN,4+2*q),
            f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} 6',setv(FIRST,1),
            opp('@s',XP,'+=','@s',GAIN),
            f'execute if score @s {XP} matches {CURVE[-1]+1}.. run '+setv(XP,CURVE[-1]),
            'function origins_private_shore_pith:cook/profession/derive',
            'title @s actionbar [{"text":"Cook Lv"},{"score":{"name":"@s","objective":"'+LV+'"}},{"text":" · "},{"score":{"name":"@s","objective":"'+XP+'"}},{"text":"/576 XP"}]',
            'return 1')
    put('tick',f'execute store result score #now {NOW} run time query gametime',setv(COUNT,20,'#twenty'),
        f'execute if score #site {WAIT} matches 1.. run scoreboard players remove #site {WAIT} 1',
        f'execute if score #site {DUE} matches 1.. run scoreboard players remove #site {DUE} 1',
        f'execute if score #site {DUE} matches 0 if score #site {OWNER} matches 1.. run '+call('node/release'),
        at_site+f'unless score #armed {G} matches 1 run kill {SEL}',
        at_site+f'if score #armed {G} matches 1 run '+call('node/tick'),
        *(f'execute as @a[scores={{{INPUT}={q}}}] at @s run '+call(f'cook/order/{q}') for q in (1,2)),
        f'scoreboard players reset * {INPUT}',
        f'execute if score #armed {G} matches 1 in minecraft:overworld positioned {COURT} '
        'as @a[distance=..1.25] at @s if '+call('eligible/cook')+' run '+call('cook/offer'))
    write('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS proposed Rushwater Siltbud & Cook (OFF)'}})
    for ev in ('load','tick'):write(f'data/minecraft/tags/function/{ev}.json',{'values':[NS+':'+ev]})
    write('origins-rushwater-siltbud-cook.json',{'schema':'origins/rushwater-siltbud-cook/1','active':False,'nativePlayed':False,
        'ediblePlantProposal':True,'existingIssuerClaim':False,'fishOrFishingAward':False,'sourceEvidence':evidence,
        'sources':{'workshop':WORKSHOP,'articunoCookCurve':SHORE},'sharedPools':1,'stockPerSuccess':1,'cooldown':COOLDOWN,
        'lease':LEASE,'qualityWindowTicks':[8,14],'cookCosts':[2,2],'nutrition':NUTRITION,'noGoldOrRepairStock':True})
    stream=BytesIO()
    with ZipFile(stream,'w') as z:
        for key,value in sorted(out.items()):z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),value.encode(),ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('root','geometry','workshop','shore','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();result=compile_pack(bind(a.root,a.geometry.read_bytes()),a.workshop.read_bytes(),a.shore.read_bytes())
    with a.out.open('xb') as f:f.write(result)
    print(sha(result))


if __name__=='__main__':main()
