"""Two certified dry route stances for using paid Reedlock Poultice (OFF)."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import compose_v8_economy as c
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from stormfern_usable_repair_reserve import bundle, js, need, read

V8='fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
REGION='e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd'
ROUTE='2ac6a61a4056792a9dcde105408b1af57e83090aeb716f6dbc3d3830e6b2d81a'
NS='origins_rushwater_field_poultice'; P='data/'+NS+'/function/'
FEET={'entry':(919,69,614),'retreat':(959,67,612)}
OUTER={'entry':(919,69,615),'retreat':(959,67,613)}
DURATION={2:12,3:18}
COOLDOWN=900
G='owrf_gate'; INPUT='owrf_order'; CLOCK='owrf_now'; LEAVE='owrf_leave'; SEEN='owrf_seen'
AGE='owrf_age'; SITE='owrf_site'; SEEN_SITE='owrf_prev'; OK='owrf_ok'; DUE='owrf_due'
COUNT='owrf_count'; AFTER='owrf_after'; BEFORE='owrf_before'
ITEM={q:f'minecraft:paper[custom_data~{{origins_craft:{{key:"reedlock_poultice",quality:{q}}}}},custom_model_data=423242]' for q in DURATION}
SPEED='data entity @s active_effects[{id:"minecraft:speed"}]'


def at(p,r=.65):return f'entity @s[x={p[0]+.5},y={p[1]},z={p[2]+.5},distance=..{r}]'
def loc(p):return ' '.join(map(str,p))
def gate(condition):return f'execute unless {condition} run return 0'
def call(name):return f'function {NS}:{name}'
def score(field,n,who='@s'):return f'score {who} {field} matches {n}'
def sv(field,n):return f'scoreboard players set @s {field} {n}'
def say(text):return 'tellraw @s '+json.dumps({'text':text})


def grade_member(ws,n,q):return ws[f'data/origins_professions/function/{n}/reedlock_poultice/{q}.mcfunction']


def bind(terrain,route):
    need(c.sha(terrain)==GEOMETRY and c.sha(route)==ROUTE,'exact signed Rushwater inputs required')
    survey=json.loads(route)
    need(survey['realm']=='zapdos' and survey['retreat_steps']==65 and survey['retreat_survives_lost_entrance_steps']==65
         and survey['status']=='first_hunt_terrain_only_no_spawns_no_install','exact existing signed dry route required')
    with ZipFile(BytesIO(terrain)) as z:
        raw=z.read('region/r.1.1.mca')
    need(c.sha(raw)==REGION,'native Rushwater region changed')
    chunks=records(raw);result={}
    for k,inside in FEET.items():
        outer=OUTER[k]
        need(survey[k]==list(inside) and survey[k+'_outer']==list(outer),'signed route feet changed')
        for which,pos,floor in (('inner',inside,'polished_tuff'),('outer',outer,'clay')):
            x,y,z=pos;cx,cz=x//16,z//16
            vox=parse_chunk(payload(chunks[cx%32+32*(cz%32)]),cx,cz,
                            persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            desc=[vox.get((x%16,h,z%16),'air') for h in (y-1,y,y+1,y+2)]
            need(desc==['minecraft:'+floor,'air','air','air'],'signed support/headroom or dry exit changed')
            result[k+'/'+which]={'feet':pos,'floor':floor,'airLayers':3}
    return result


def build(economy,terrain,route):
    out={}
    packs=read(economy,V8)
    meta=json.loads(packs['Compatibility-Proof.json'])
    key=c.NAMES['workshop']; w_pin=meta['members'][key]
    workshop=read(packs[c.REVIEW+key],w_pin)
    feet=bind(terrain,route)
    need(b'owrp_leaves minecraft.custom:minecraft.leave_game' in workshop[c.fern.P+'load.mcfunction'],
         'current workshop session counter changed')
    for grade in DURATION:
        receipt=grade_member(workshop,'craft',grade)
        product=grade_member(workshop,'conservation/deliver/craft',grade)
        existing=grade_member(workshop,'use',grade)
        need(ITEM[grade].encode() in existing and f'minecraft:speed {grade+2} 0'.encode() in existing
             and b'safety/usable_stormfern_reserve' in receipt
             and f'key:"reedlock_poultice",quality:{grade}'.encode() in product,
             'current paid provenance, consumption or protected reserve changed')
    need(json.loads(workshop['data/origins_professions/item_modifier/consume_one.json'])==
         [{'function':'minecraft:set_count','count':-1,'add':True}],
         'existing decrement modifier changed')
    def put(name,*lines):out[P+name+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    out['pack.mcmeta']=js({'pack':{'pack_format':48,'description':'Rushwater Field Poultice Q2/Q3 (OFF)'}})
    for hook in ('load','tick'):
        out[f'data/minecraft/tags/function/{hook}.json']=js({'values':[f'{NS}:{hook}']})
    volatile=(INPUT,SEEN,SEEN_SITE,SITE)
    put('load',*(f'scoreboard objectives add {k} dummy' for k in
        (G,CLOCK,LEAVE,SEEN,AGE,SITE,SEEN_SITE,OK,DUE,COUNT,AFTER,BEFORE)),
        f'scoreboard objectives add {INPUT} trigger',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {k}' for k in volatile))
    deps=(gate(score('owca_gate',1,'#armed')),gate(score('owpa_gate',1,'#armed')),
          gate(score('owxt_gate',1,'#armed')),gate(score('owrp_gate',1,'#zapdos')),
          gate(score('owxw_gate',1,'#zapdos')))
    put('operator/arm',*deps,gate('dimension minecraft:overworld'),
        f'scoreboard players set #armed {G} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {G} 0',
        *(f'scoreboard players reset * {k}' for k in volatile),'return 1')
    put('profile',gate(score(G,1,'#armed')),*deps,gate('dimension minecraft:overworld'),
        gate(score(CLOCK,'0..2147482700','#field')),
        gate('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,'
             'scores={owz_realm=2,owpa_home=2,owz_entry_safe=..0,owxw_r2=4,owrp_2_alch=1..},nbt={OnGround:1b,DeathTime:0s}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        gate('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    for i,(name,p) in enumerate(FEET.items(),1):
        local=[gate(at(p))]
        for side in ('inner','outer'):
            row=feet[name+'/'+side]
            x,y,z=row['feet']
            local += [gate('loaded '+loc((x,y,z))),
                      gate('block '+loc((x,y-1,z))+' minecraft:'+row['floor']),
                      *(gate('block '+loc((x,h,z))+' minecraft:air') for h in (y,y+1,y+2))]
        put('site/'+name,*local,sv(SITE,i),'return 1')
    put('scope',gate(call('profile')),sv(SITE,0),
        *(f'execute if {call("site/"+name)} run return 1' for name in FEET),'return 0')
    put('fresh',gate(score(SEEN,'0..')),gate(f'score @s {LEAVE} = @s owrp_leaves'),
        gate(f'score @s {SITE} = @s {SEEN_SITE}'),
        f'scoreboard players operation @s {AGE} = #field {CLOCK}',
        f'scoreboard players operation @s {AGE} -= @s {SEEN}',
        gate(score(AGE,'0..1')),'return 1')
    offer=[{'text':'Paid Reedlock Poultice field dose: one Q2/Q3, no stacking. '}]
    for key in DURATION:
        offer.append({'text':f'[Q{key} · {DURATION[key]}s] ', 'color':'aqua',
                     'clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {key}'}})
    put('offer','scoreboard players add @s owrp_leaves 0',
        f'scoreboard players operation @s {LEAVE} = @s owrp_leaves',
        f'scoreboard players operation @s {SEEN_SITE} = @s {SITE}',
        f'scoreboard players operation @s {SEEN} = #field {CLOCK}',
        f'scoreboard players enable @s {INPUT}',
        f'execute unless entity @s[tag=owrf.offer] run tellraw @s '+json.dumps(offer),'tag @s add owrf.offer')
    put('clear','tag @s remove owrf.offer',*(f'scoreboard players reset @s {f}' for f in volatile))
    for q,seconds in DURATION.items():
        item=ITEM[q]
        put(f'apply/{q}',gate(call('scope')),gate(call('fresh')),gate(score(INPUT,q)),sv(INPUT,0),
            f'execute if score @s {DUE} > #field {CLOCK} run return run '+say('Your field dose is recovering. Nothing spent.'),
            f'execute if {SPEED} run return run '+say('Your current Speed remains unchanged. Nothing spent.'),
            sv(BEFORE,-1),f'execute store result score @s {BEFORE} if items entity @s weapon.offhand {item}',
            gate(score(BEFORE,'1..64')),sv(OK,0),
            f'execute store success score @s {OK} run item modify entity @s weapon.offhand origins_professions:consume_one',
            gate(score(OK,1)),
            sv(AFTER,-1),f'execute store result score @s {AFTER} if items entity @s weapon.offhand {item}',
            f'scoreboard players operation @s {COUNT} = @s {BEFORE}',f'scoreboard players remove @s {COUNT} 1',
            gate(f'score @s {AFTER} = @s {COUNT}'),
            f'execute if {score(AFTER,0)} if items entity @s weapon.offhand * run return 0',
            f'scoreboard players operation @s {DUE} = #field {CLOCK}',f'scoreboard players add @s {DUE} {COOLDOWN}',
            f'effect give @s minecraft:speed {seconds} 0 true',
            say(f'Reedlock Poultice Q{q} used: Speed I for {seconds} seconds.'))
    put('client',gate(call('scope')),
        *(f'execute if {score(INPUT,q)} run '+call(f'apply/{q}') for q in DURATION),
        sv(INPUT,0),call('offer'))
    put('tick',f'execute store result score #field {CLOCK} run time query gametime',
        gate(score(G,1,'#armed')),
        f'execute as @a at @s unless {call("scope")} run '+call('clear'),
        *(f'execute in minecraft:overworld positioned {p[0]+.5} {p[1]} {p[2]+.5} as @a[distance=..1] at @s '
          f'if {call("scope")} run '+call('client') for p in FEET.values()))
    out['origins-rushwater-field-poultice.json']=js({
        'schema':'origins/rushwater-field-poultice/1','active':False,'economyPeerSha256':V8,'workshopPeerSha256':w_pin,
        'geometrySha256':GEOMETRY,'routeSha256':ROUTE,'nativeRegionSha256':REGION,
        'twoSignedDryStances':feet,'existingRouteEdges':65,'speedSeconds':DURATION,'cooldownTicks':COOLDOWN,
        'q1Unchanged':True,'benchUnchanged':True,'noNewProviderOrRecipe':True,
        'debitBeforeEffect':True,'exactNativeUnitDeltaRequired':True,'noAdditionalXpOrGold':True})
    return bundle(out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('economy','terrain','route','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw=build(a.economy.read_bytes(),a.terrain.read_bytes(),a.route.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(c.sha(raw),a.out)


if __name__=='__main__':main()
