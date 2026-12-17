"""Compile physically checked same-realm duo progression into a dormant Lab pack."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
if __package__:
    from .compile_encounters import compile_contracts
else:
    from compile_encounters import compile_contracts

STAGES=('prepare','test','combine')
REALM_CODE={'articuno':1,'zapdos':2,'moltres':3}
PACK='origins_duo'
LAB={
'articuno':('Articuno-Stillwing-to-Whiteout-Roost.json','762821d8a116458aeb224ab0c8a982f6c73cd4b716c886ab1f0588440ac2c3cc',(0,0)),
'zapdos':('Zapdos-Stormlee-to-Thunderhead.json','540df7eb494af0142939813954d9a1da33c494db33a4620ad638a5ec7442152e',(-1024,768)),
'moltres':('Moltres-Emberwell-to-Ashen-Crown.json','652c5bf4ba958252f05bf19520e6a2167a2ed7c228bd24562e1ac2a3b20c72f7',(1024,768))}
LEGACY={'moraine':('om_drain','om_gauge','om_return'),
        'reedglass':('orsg_intake','orsg_inspection','orsg_relief'),
        'cinderline':('ocq_survey_desk','ocq_fracture','ocq_vent_sightline')}
LAYOUT='d0dcda0aef06b482e1ea3513748f62dae84ed2c53f9f70ca4badbe00a9e49651'
AIR={'air','cave_air','void_air','short_grass','fern','snow'}
UNSAFE=AIR|{'water','lava','magma_block','fire','soul_fire','powder_snow'}

def reachable(w,start,required):
    overrides={tuple(p[:3]):p[3] for p in w['blocks']}
    def at(x,y,z):
        if (x,y,z) in overrides:return overrides[x,y,z]
        h,m,wet=w['terrain'][z][x]
        if y==h:return m
        if y<h:return 'stone'
        return 'water' if wet is not None and y<=wet else 'air'
    def permit(x,y,z):
        return (0<=x<w['width'] and 0<=z<w['depth'] and w['base_y']<y<160
                and at(x,y-1,z) not in UNSAFE and at(x,y,z) in AIR and at(x,y+1,z) in AIR)
    if not permit(*start):raise ValueError(('bad entry',start))
    seen={start};q=deque([start]);required=set(required)
    while q and not required.issubset(seen):
        x,y,z=q.popleft()
        for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            for k in (y,y+1,y-1):
                pos=(a,k,b)
                if pos in seen or not permit(*pos):continue
                if k>y and at(x,k+1,z) not in AIR:continue
                if k<y and at(a,y+1,b) not in AIR:continue
                seen.add(pos);q.append(pos)
    if not required.issubset(seen):raise ValueError(('unreachable',sorted(required-seen)))
    return {p:at(p[0],p[1]-1,p[2]) for p in required}

def validate(world_zero,assets):
    raw=(assets/'non-canonical-layout.json').read_bytes()
    if sha256(raw).hexdigest()!=LAYOUT:raise ValueError('unreviewed Lab layout')
    manifest=json.loads(raw)
    declared={x['realm']:tuple(x['origin']) for x in manifest['districts']}
    if declared!={n:v[2] for n,v in LAB.items()}:raise ValueError('coordinates differ')
    compiled=compile_contracts(world_zero,declared)['contracts']
    for spec in compiled:
        name,digest,_=LAB[spec['realm']]
        payload=(assets/name).read_bytes()
        if sha256(payload).hexdigest()!=digest:raise ValueError('unreviewed voxel content')
        w=json.loads(payload);local=spec['localAnchors']
        supports=reachable(w,local['return'],[local[k] for k in STAGES])
        for k in STAGES:
            x,y,z=local[k]
            reachable(w,(x,y,z),[local['return']])
        spec['labEvidence']={'source':name,'sha256':digest,'finiteDryReturn':True,
            'supports':{k:supports[local[k]] for k in STAGES}}
    return compiled

def build(out,specs,commands_enabled=False):
    def put(p,text):
        f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text+'\n')
    def js(p,o):put(p,json.dumps(o,indent=2,ensure_ascii=False))
    def fn(p,s):put(f'data/{PACK}/function/'+p+'.mcfunction',s)
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS private Lab duo proof; never native victory'}})
    # Even when command hooks are built, an independently verified authority
    # must explicitly arm #armed. We never provide a player-accessible grant.
    for n in ('load','tick'):
        js(f'data/minecraft/tags/function/{n}.json',{'values':[f'{PACK}:{n}'] if commands_enabled else []})
    fields=('control','group','run','role','site','seen','stage','boundg','boundr','bounds','expires','clock')
    fn('load','\n'.join([*(f'scoreboard objectives add ogp_{n} dummy' for n in fields),'scoreboard players set #armed ogp_control 0','scoreboard players set #period ogp_clock 20']))
    core='if score #build owz_state matches 2 if score #armed ogp_control matches 1 if score #now ogp_clock matches 0..'
    fn('tick','\n'.join([
        'execute store result score #now ogp_clock run time query gametime',
        'scoreboard players operation #beat ogp_clock = #now ogp_clock',
        'scoreboard players operation #beat ogp_clock %= #period ogp_clock',
        *[f'execute in minecraft:overworld positioned {s["worldAnchors"]["prepare"][0]+.5} {s["worldAnchors"]["prepare"][1]} {s["worldAnchors"]["prepare"][2]+.5} {core} if entity @a[distance=..52,scores={{owz_realm={REALM_CODE[s["realm"]]}}}] run function {PACK}:anchors/{s["id"]}' for s in specs]
    ]))
    # These five inputs are written only by the trusted adapter:
    # group/run ticket/role/site/expiration, and never by a player action.
    fn('authority/admit',f'''execute {core} if score @s ogp_group matches 1.. if score @s ogp_run matches 1.. if score @s ogp_role matches 1..2 if score @s ogp_site matches 1..3 if score @s ogp_expires > #now ogp_clock run function {PACK}:authority/snapshot''')
    fn('authority/snapshot',f'''execute unless score @s ogp_seen matches 0.. run scoreboard players set @s ogp_seen 0
execute if score @s ogp_run > @s ogp_seen run function {PACK}:authority/bind''')
    fn('authority/bind','''scoreboard players operation @s ogp_seen = @s ogp_run
scoreboard players operation @s ogp_boundg = @s ogp_group
scoreboard players operation @s ogp_boundr = @s ogp_role
scoreboard players operation @s ogp_bounds = @s ogp_site
scoreboard players set @s ogp_stage 0''')
    fn('authority/revoke','''scoreboard players reset @s ogp_group
scoreboard players reset @s ogp_run
scoreboard players reset @s ogp_role
scoreboard players reset @s ogp_site
scoreboard players reset @s ogp_expires
scoreboard players reset @s ogp_boundg
scoreboard players reset @s ogp_boundr
scoreboard players reset @s ogp_bounds
scoreboard players reset @s ogp_stage''')
    valid='if score @s ogp_run = @s ogp_seen if score @s ogp_group = @s ogp_boundg if score @s ogp_role = @s ogp_boundr if score @s ogp_site = @s ogp_bounds if score @s ogp_expires > #now ogp_clock'
    for s in specs:
        name=s['id'];realm=REALM_CODE[s['realm']]
        markers=[]
        for stage,key in enumerate(STAGES):
            x,y,z=s['worldAnchors'][key]
            x,z=x+.5,z+.5
            label=f'{name}/{key}';tag=f'ogp_{name}_{key}'
            actor=1+stage%2;peer=3-actor
            isolated=f'unless entity @e[type=interaction,tag={LEGACY[name][stage]},distance=..1.2]'
            # Physical point is rendered via particles only while armed; it
            # cannot count as Cobblemon/guardian proof or alter a route.
            markers.append(f'execute positioned {x} {y} {z} {isolated} unless entity @e[type=interaction,tag={tag},distance=..0.2] run summon interaction ~ ~ ~ {{Tags:["{tag}"],width:1.2f,height:1.7f,response:1b}}')
            markers.append(f'execute positioned {x} {y+1} {z} {isolated} if score #beat ogp_clock matches 0 as @a[distance=..12,gamemode=!spectator,scores={{owz_realm={realm},ogp_site={realm},ogp_stage={stage}}}] run particle minecraft:enchant ~ ~ ~ 0.2 0.25 0.2 0 8 normal @s')
            js(f'data/{PACK}/advancement/{label}.json',{'criteria':{'touch':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["'+tag+'"]}'}}}},'rewards':{'function':f'{PACK}:{label}'}})
            start=f'execute at @s if dimension minecraft:overworld positioned {x} {y} {z} {core} {isolated} if entity @s[distance=..2.8,gamemode=!spectator,scores={{owz_realm={realm},ogp_site={realm},ogp_role={actor},ogp_stage={stage},ogp_group=1..,ogp_run=1..}}] {valid}'
            fn(label,f'advancement revoke @s only {PACK}:{label}\n{start} run function {PACK}:match/{label}')
            peers=f'@a[distance=..2.8,scores={{owz_realm={realm},ogp_site={realm},ogp_role={peer},ogp_stage={stage},ogp_group=1..,ogp_run=1..}}]'
            fn('match/'+label,f'''tag @a[tag=ogp_actor] remove ogp_actor
tag @a[tag=ogp_peer] remove ogp_peer
tag @s add ogp_actor
scoreboard players set #matches ogp_control 0
execute as {peers} at @s if dimension minecraft:overworld if score @s ogp_group = @a[tag=ogp_actor,limit=1] ogp_group if score @s ogp_run = @a[tag=ogp_actor,limit=1] ogp_run {valid} run function {PACK}:mark
execute if score #matches ogp_control matches 1 run function {PACK}:accepted/{label}
execute unless score #matches ogp_control matches 1 run title @s actionbar {{"text":"Necesitas al compañero inscrito de la misma etapa, junto al control.","color":"yellow"}}
tag @a[tag=ogp_actor] remove ogp_actor
tag @a[tag=ogp_peer] remove ogp_peer''')
            msg=['Preparación conjunta registrada. Cambien quién confirma.',
                 'Prueba conjunta registrada. Confirma el primer rol en la combinación.',
                 'Ruta cooperativa acreditada. Esto no equivale a una victoria.'][stage]
            fn('accepted/'+label,'\n'.join([
                'scoreboard players add @s ogp_stage 1','scoreboard players add @a[tag=ogp_peer,limit=1] ogp_stage 1',
                'title @s actionbar '+json.dumps({'text':msg,'color':'aqua'},ensure_ascii=False),
                'title @a[tag=ogp_peer,limit=1] actionbar '+json.dumps({'text':msg,'color':'aqua'},ensure_ascii=False)]))
        fn('anchors/'+name,'\n'.join(markers))
    fn('mark','tag @s add ogp_peer\nscoreboard players add #matches ogp_control 1')
    js('proof-manifest.json',{'schema':'origins/duo-lab/1','liveAuthority':False,'nativeVictory':False,
      'hooks':commands_enabled,'labOnly':True,'contracts':specs})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('world_zero',type=Path);p.add_argument('lab_assets',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--enable-private-proof-hooks',action='store_true')
    a=p.parse_args();build(a.output,validate(a.world_zero,a.lab_assets),a.enable_private_proof_hooks)
