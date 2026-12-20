"""One OFF Sootcap candidate on signed Ember Scrape and its Emberwell Cook chain."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_tool_issue import SLOTS
from crafting_profession_levels import CURVE,G as XP_GATE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from moltres.ashford_ember_scrape import navigate

NS='origins_private_ember_scrape_cook'; B='data/'+NS+'/function/'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
HUNT='78ff62c793bc8b9a1e6a3ffd89d08deb7adc7cd4e6340f391b2e2b264fef6dcc'
JOB='ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d'
REGIONS={-3:'6eeca455df18b909492d1d83d026d63cbb97ef571c17e0d0fe581467bbbd4b96',
         -2:'b9c32ae23f41e8f6c9a9d253a229f5dfe4eec22d38f23360680ec32c5abf62ef'}
WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
SHORE='4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae'
HOST=(-1015,87,631); STAND=(-1014,87,631); BED=(-1015,86,631); SOIL=(-1015,85,631)
CENTER=(-1014.20,87,631.5); COURT='-895.5 104 673.5'
COOLDOWN=840; LEASE=96
G='owsc_gate'; INPUT='owsc_order'; NOW='owsc_now'; HIT='owsc_hit'; DELTA='owsc_dt'
OWNER='owsc_owner'; LEFT='owsc_left'; DUE='owsc_lease'; WAIT='owsc_wait'; LAST='owsc_last'
TAPS='owsc_taps'; QUALITY='owsc_grade'
WITNESS='owsc_own'; MARKS='owsc_marks'; SLOT='owsc_slot'; COUNT='owsc_count'; OK='owsc_ok'
PAID='owsc_paid'; RECEIPT='owsc_receipt'; SEEN='owsc_seen'; ROOM='owsc_wleave'; FIRST='owsc_first'
PRACTICE='owrp_3_cook'; XP='owcpx_cook_xp'; LV='owcpx_cook_lv'; GAIN='owsc_gain'
THING='owsc.sootcap'; SEL=f'@e[type=minecraft:interaction,tag={THING},distance=..0.14]'
PROFILE='@s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,nbt={OnGround:1b,DeathTime:0s},scores={owz_realm=3,owz_entry_safe=..0,owze_id=1..}]'
CRAFT_CAP=3
NUTRITION={1:(1,'1.0f'),2:(2,'1.2f'),3:(3,'1.4f')}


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
    return f'minecraft:nether_sprouts[custom_data={{origins_ember_scrape:{{sootcap:1b,quality:{q}}}}},!minecraft:custom_model_data]'


def plant(q):
    return f"""minecraft:nether_sprouts[custom_data={{origins_ember_scrape:{{sootcap:1b,quality:{q}}}}},custom_name='{json.dumps({"text":f"Sootcap Q{q}"})}']"""


def food(q):
    n,s=NUTRITION[q]
    return f"""minecraft:cookie[custom_data={{origins_ember_scrape:{{crumble:1b,quality:{q}}}}},custom_name='{json.dumps({"text":f"Cinder Cap Crumble Q{q}"})}',food={{nutrition:{n},saturation:{s},can_always_eat:0b,eat_seconds:2.4f}}]"""


def pinned(raw,pin):
    need(sha(raw)==pin,'expected exact reviewed source')
    return raw


def bind(root,archive):
    proof=json.loads(pinned((root/'hunts/Ashford-Ember-Scrape-Proof.json').read_bytes(),HUNT))
    job=json.loads(pinned((root/'hunts/Ashford-Ember-Scrape-Sparse-Job.json').read_bytes(),JOB))
    need(proof['realm']=='moltres' and proof['spawn_state']=='not_wired' and proof['fluids']==0
         and job['job_id']=='ember_scrape','expected exact dry dormant Ember Scrape')
    cells={(16*c['cx']+x,y,16*c['cz']+z):v.removeprefix('minecraft:')
          for c in job['chunks'] if c['realm']=='moltres'
          for x,z,a,b,v in c['columns'] for y in range(a,b+1)}
    orig={}
    with ZipFile(BytesIO(pinned(archive,GEOMETRY))) as z:
        packs={rx:records(pinned(z.read(f'region/r.{rx}.1.mca'),dg)) for rx,dg in REGIONS.items()}
    for cx in range(-65,-60):
        for cz in range(36,41):
            pkt=packs[cx//32].get(cx%32+32*(cz%32))
            if not pkt:continue
            orig.update({(cx*16+x,y,cz*16+t):v.removeprefix('minecraft:')
                for (x,y,t),v in parse_chunk(payload(pkt),cx,cz,persistent_spruce=True,wetland_plants=True,
                                         extra_dry={'moss_block'}).items()})
    expected={SOIL:'basalt',BED:'air',HOST:'air',(-1015,88,631):'air',(-1014,86,631):'basalt',
              STAND:'air',(-1014,88,631):'air',(-1016,88,631):'blackstone',(-1015,88,633):'basalt'}
    footprint={BED:'podzol',HOST:'brown_mushroom'}
    need(all(orig.get(k,'air')==cells.get(k,'air')==v for k,v in expected.items())
         and not footprint.keys()&orig.keys(),'existing native and authored shaded footprint differ')
    protect={tuple(t) for lane in ('east_outbound','west_outbound','shelter_spur') for t in proof[lane]}
    need(all((x-a)**2+(z-c)**2>4 for x,_,z in footprint for a,_,c in protect)
         and all(v not in {'water','lava'} for p,v in orig.items() if abs(p[0]-HOST[0])+abs(p[2]-HOST[2])<=3),
         'candidate intersects trail buffer or a wet/hot fluid')
    pts=tuple(tuple(x) for x in proof['retreat_check']['source_join_feet'])
    pts+=tuple(tuple(proof[k]) for k in ('field','quiet_ledge'))
    pts+=tuple(tuple(x) for x in proof['habitat_candidate_cells'])+(STAND,)
    after=orig|footprint
    distances=[]
    for a in pts:
        vals=[]
        for b in pts:
            before=len(navigate(orig,a,b))-1
            need(before==len(navigate(after,a,b))-1,'changed an existing entrance, habitat, or retreat distance')
            vals.append(before)
        distances.append(vals)
    return {'expected':list(expected.items()),'footprint':list(footprint.items()),'stand':STAND,'waypoints':pts,
            'dryDistancesUnchanged':distances,'quietLedgeSteps':7,'eastJoinSteps':56,'westJoinSteps':41,
            'regionSha256':REGIONS,'nativeSourceSha256':GEOMETRY,'fluidCellsWritten':0}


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
    known=tuple(o for o in (G,NOW,HIT,DELTA,OWNER,LEFT,DUE,WAIT,LAST,TAPS,QUALITY,WITNESS,MARKS,SLOT,COUNT,OK,PAID,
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
        guard('entity @s[x=-1013.5,y=87,z=631.5,distance=..0.76]'),
        'execute if items entity @s weapon.mainhand * run return 0','return 1')
    put('node/release',*(setv(o,0,'#site') for o in (OWNER,LEFT,DUE,LAST,TAPS,QUALITY)))
    first=(opp('#site',OWNER,'=','@s','owze_id'),opp('#site',LEFT,'=','@s','owrp_leaves'),
           opp('#site',LAST,'=','#now',NOW),setv(DUE,LEASE,'#site'),setv(TAPS,1,'#site'),setv(QUALITY,1,'#site'))
    put('node/take',guard(call('eligible/node')),guard(score(WAIT,0,'#site')),guard(score(MARKS,1,'#site')),
        'scoreboard players add @s owrp_leaves 0',
        f'execute if score #site {OWNER} matches 1.. if score #site {OWNER} = @s owze_id unless score #site {LEFT} = @s owrp_leaves run '+call('node/release'),
        f'execute if score #site {OWNER} matches 0 run return run '+call('node/first'),
        guard('score #site '+OWNER+' = @s owze_id'),guard('score #site '+LEFT+' = @s owrp_leaves'),
        opp('@s',DELTA,'=','#now',NOW),opp('@s',DELTA,'-=','#site',LAST),
        guard(score(DELTA,'5..')),guard(score(TAPS,'1..2','#site')),
        f'execute if score #site {TAPS} matches 1 run return run '+call('node/second'),
        setv(OK,0),opp('@s',QUALITY,'=','#site',QUALITY),
        f'execute if score @s {DELTA} matches 7..11 run scoreboard players add @s {QUALITY} 1',
        *(f'execute if score @s {QUALITY} matches {q} run '+call(f'node/deliver/{q}') for q in (1,2,3)),
        f'execute unless score @s {OK} matches 1 run return run '+say('Free one slot. No Sootcap or stock spent.'),
        opp('@s',WITNESS,'=','@s','owze_id'),setv(WAIT,COOLDOWN,'#site'),call('node/release'),
        say('One genuine Ember Scrape Sootcap gathered. Three of one quality cook at Emberwell.'))
    put('node/first',*first,say('Sootcap claimed. Tap twice more; follow two spark windows for Q3.'),'return 1')
    put('node/second',f'execute if score @s {DELTA} matches 7..11 run scoreboard players add #site {QUALITY} 1',
        setv(TAPS,2,'#site'),opp('#site',LAST,'=','#now',NOW),setv(DUE,LEASE,'#site'),
        say('One tap remains. Watch for the sparks again.'),'return 1')
    for q in (1,2,3):
        put(f'node/deliver/{q}',*(f'execute if score @s {OK} matches 0 unless items entity @s {slot} * '
            f'store success score @s {OK} run item replace entity @s {slot} with {plant(q)} 1' for slot in SLOTS))
    put('node/read',setv(HIT,-1,'#hit'),
        f'execute if data entity @s attack.timestamp store result score #hit {HIT} run data get entity @s attack.timestamp 1',
        opp('#hit',DELTA,'=','#now',NOW),opp('#hit',DELTA,'-=','#hit',HIT),
        f'execute if data entity @s attack if score #hit {DELTA} matches 0..1 on attacker at @s run '+call('node/take'),
        'execute if data entity @s attack run data remove entity @s attack')
    put('node/tick',
        f'execute unless function {NS}:shape run kill {SEL}',
        f'execute if function {NS}:shape if entity @a[distance=..12,gamemode=adventure,scores={{owz_realm=3}}] unless entity {SEL} '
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
        f'execute if score #site {OWNER} matches 1.. if score #quality {DELTA} matches 7..11 '
        'run particle minecraft:crit ~ ~0.4 ~ 0.08 0.08 0.08 0 1 normal @a[distance=..7]',
        f'execute as {SEL} run {call("node/read")}')
    put('eligible/cook',guard(call('eligible')),guard(score('owrp_gate',1,'#moltres')),
        guard('score @s '+WITNESS+' = @s owze_id'),guard('entity @s[x=-895.5,y=104,z=673.5,distance=..1.25]'),
        guard('function origins_professions:court/moltres'),'return 1')
    put('cook/offer','scoreboard players add @s owrp_leaves 0',opp('@s',SEEN,'=','#now',NOW),
        opp('@s',ROOM,'=','@s','owrp_leaves'),f'scoreboard players enable @s {INPUT}',
        f'execute unless entity @s[tag=owsc.menu] run tellraw @s '+json.dumps([
            {'text':'Ember Scrape Cook: spend 3 genuine Sootcaps of one quality. '},
            *[{'text':f'[Q{q} ration] ','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {q}'}} for q in (1,2,3)]]),
        'tag @s add owsc.menu')
    for q in (1,2,3):
        put(f'cook/order/{q}',guard(score(INPUT,q)),setv(INPUT,0),guard(call('eligible/cook')),
            guard('score @s '+ROOM+' = @s owrp_leaves'),guard(score(SEEN,'0..')),
            opp('@s',DELTA,'=','#now',NOW),opp('@s',DELTA,'-=','@s',SEEN),guard(score(DELTA,'0..1')),
            setv(COUNT,0),setv(SLOT,0),setv(PAID,0),setv(RECEIPT,0),setv(OK,0),
            f'execute store result score @s {COUNT} run clear @s {stock(q)} 0',
            f'execute unless score @s {COUNT} matches 3.. run return run '+say('Need three authentic Sootcaps of the selected quality.'),
            *(f'execute if score @s {SLOT} matches 0 unless items entity @s {slot} * run '+setv(SLOT,k)
              for k,slot in enumerate(SLOTS,1)),
            guard(score(SLOT,'1..36')),setv(COUNT,0),
            f'execute store result score @s {COUNT} run clear @s {stock(q)} 3',guard(score(COUNT,3)),
            setv(PAID,q),call(f'cook/deliver/{q}'),guard(score(OK,1)),setv(RECEIPT,q),call(f'cook/award/{q}'),
            say(f'Paid Q{q} Cinder Cap Crumble delivered. Eat it when hungry.'))
        put(f'cook/deliver/{q}',guard(score(PAID,q)),setv(PAID,0),setv(OK,0),
            *(f'execute if score @s {SLOT} matches {k} unless items entity @s {slot} * '
              f'store success score @s {OK} run item replace entity @s {slot} with {food(q)} 1'
              for k,slot in enumerate(SLOTS,1)),setv(SLOT,0))
        put(f'cook/award/{q}',guard(score(RECEIPT,q)),setv(RECEIPT,0),guard(score(OK,1)),setv(OK,0),
            guard(call('eligible/cook')),f'scoreboard players add @s {PRACTICE} 0',
            f'execute if score @s {PRACTICE} matches 0..{CRAFT_CAP-1} run scoreboard players add @s {PRACTICE} 1',
            guard(score(XP_GATE,1,'#armed')),f'scoreboard players add @s {FIRST} 0',guard(score(FIRST,'0..1')),
            f'scoreboard players add @s {XP} 0',guard(score(XP,f'0..{CURVE[-1]}')),setv(GAIN,6+2*q),
            f'execute if score @s {FIRST} matches 0 run scoreboard players add @s {GAIN} 8',setv(FIRST,1),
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
        *(f'execute as @a[scores={{{INPUT}={q}}}] at @s run '+call(f'cook/order/{q}') for q in (1,2,3)),
        f'scoreboard players reset * {INPUT}',
        f'execute if score #armed {G} matches 1 in minecraft:overworld positioned {COURT} '
        'as @a[distance=..1.25] at @s if '+call('eligible/cook')+' run '+call('cook/offer'))
    write('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS proposed Ember Scrape Sootcap & Cook (OFF)'}})
    for ev in ('load','tick'):write(f'data/minecraft/tags/function/{ev}.json',{'values':[NS+':'+ev]})
    write('origins-ember-scrape-sootcap-cook.json',{'schema':'origins/rushwater-sootcap-cook/1','active':False,'nativePlayed':False,
        'ediblePlantProposal':True,'existingIssuerClaim':False,'fishOrFishingAward':False,'sourceEvidence':evidence,
        'sources':{'workshop':WORKSHOP,'articunoCookCurve':SHORE},'sharedPools':1,'stockPerSuccess':1,'cooldown':COOLDOWN,
        'lease':LEASE,'qualityWindowTicks':[7,11],'requiredHits':3,'cookCosts':[3,3,3],'nutrition':NUTRITION,'noGoldOrRepairStock':True})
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
