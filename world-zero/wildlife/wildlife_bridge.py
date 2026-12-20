"""Compile one explicit private wildlife cohort; default profiles emit no executable pack."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
NS='origins_wild'
CODES={'Articuno':1,'Zapdos':2,'Moltres':3}
AIR={'air','cave_air','void_air'}
FLOOR={'stone','tuff','andesite','dirt','grass_block','coarse_dirt','podzol','dirt_path','snow_block','gravel','packed_mud','clay','sand','red_sand','basalt','blackstone','deepslate'}
BEHAVIOR={'passive','defensive','aggressive'}
def check(catalog,profile):
    r=next((v for v in catalog['registry'] if v['id']==profile['family']),None)
    if not r or r['species'].lower()!=profile['species'] or profile['realm'] not in r['realms']:raise ValueError('not a registered realm base')
    if profile['behavior'] not in BEHAVIOR or profile['medium'] not in {'land','water'}:raise ValueError('invalid habitat or behavior')
    if not re.fullmatch(r'[a-z]+',profile['species']) or not 1<=profile['level']<=10:raise ValueError('invalid species or level')
    return r

def validate(catalog,profile,spec,g,actual_sha):
    check(catalog,profile)
    if spec.get('private_only') is not True or spec.get('realm')!=profile['realm'] or spec.get('dimension')!='minecraft:overworld' or spec.get('terrain_sha256')!=actual_sha or not re.fullmatch(r'[a-f0-9]{64}',actual_sha):
        raise ValueError('scope must be explicit private realm placement on exact geometry')
    if spec.get('backend') not in ('mock','native'):raise ValueError('backend must be explicit')
    if spec['backend']=='native' and (spec.get('native_console_proof'), profile['family'], profile['species'], profile['level']) != ('cobblemon-1.8.4-swinub-nbt-only','F028','swinub',3):raise ValueError('unpinned native experiment')
    lowx,lowz,highx,highz=spec['world_box']
    x,y,z=spec['anchor']
    bounds=spec.get('protected_boxes',[])
    if not all(type(v) is int for v in [lowx,lowz,highx,highz,x,y,z]) or not 3<=lowx<=x-6 or not x+6<=highx<g['width']-3 or not 3<=lowz<=z-6 or not z+6<=highz<g['depth']-3 or not -63<=y<=317:raise ValueError('unsafe leash box or dimensions')
    if not bounds or any(not(highx+24<a or b+24<lowx or highz+24<c or d+24<lowz) for a,c,b,d in bounds):raise ValueError('protected buffer')
    if profile.get('local_anchor')!=spec.get('authored_local_anchor'):raise ValueError('unreviewed source anchor')
    # Current native integration uses the authored origin unchanged; other realms must have a
    # signed world translation and real protected sites before a separate manifest may exist.
    if tuple(spec['anchor'])!=tuple(profile['local_anchor']) or spec.get('world_mapping')!='verified_identity':raise ValueError('unverified world transform')
    a=g.get('realms',{}).get(profile['realm'].lower(),{})
    if a.get('status')!='built' or profile['realm']!='Articuno':raise ValueError('no reviewed continental placement')
    sx,sy,sz=a['anchor']
    if not any(a<=sx<=b and c<=sz<=d for a,c,b,d in bounds):raise ValueError('missing sanctuary protection')
    o={(i,k,j):block for i,k,j,block in g['blocks']}
    def block(i,k,j):
        if (i,k,j) in o:return o[i,k,j]
        h,m,w=g['terrain'][j][i]
        return m if k==h else 'stone' if k<h else 'water' if w is not None and k<=w else 'air'
    def dry(i,k,j):return block(i,k-1,j) in FLOOR and block(i,k,j) in AIR and block(i,k+1,j) in AIR
    if profile['medium']=='land':
        if not dry(x,y,z) or not all(any(dry(i,k,j) for k in (y,y-1,y+1))
            for i in range(x-1,x+2) for j in range(z-1,z+2)):raise ValueError('unsuitable dry pad')
    else:
        if not all(block(i,y+n,j)=='water' for i in range(x-1,x+2) for j in range(z-1,z+2) for n in (-1,0,1)):raise ValueError('water depth or width too small')
        if profile['behavior']!='passive':raise ValueError('underwater warning/pressure not supported')
    return lowx,lowz,highx,highz,x,y,z,block(x,y-1,z)

def build(catalog,profile,spec,g,actual_sha,*,historical_replay=False):
    a,c,b,d,x,y,z,floor=validate(catalog,profile,spec,g,actual_sha)
    return _emit(profile,spec,(a,c,b,d,x,y,z,floor),historical_replay=historical_replay)

def _emit(profile,spec,placement,*,installation_gate=None,warning_only=False,historical_replay=False):
    a,c,b,d,x,y,z,floor=placement
    native=spec['backend']=='native'; et='cobblemon:pokemon' if native else 'minecraft:husk'
    mode=profile['behavior']; sp=profile['species']
    data={}
    def j(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
    def obj(path,o):data[path]=j(o)
    def fn(name,*lines):data[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def call(name):return f'function {NS}:{name}'
    X=x+.5;Z=z+.5
    arena=f'x={a},y={y-5},z={c},dx={b-a},dy=10,dz={d-c}'
    user=f'@s[{arena},gamemode=adventure,tag=owzw.opt_in,scores={{owz_realm={CODES[profile["realm"]]},owz_entry_safe=..0}}]'
    # A dead opted-in actor can still be selected before death animation finishes.
    # Retain prior replay bytes only, not the old production-demand semantics.
    demand_vitals='' if historical_replay else ',nbt={DeathTime:0s},nbt=!{Health:0.0f}'
    entity=f'@e[type={et},tag=owzw.local]'
    tag_window=f'@e[type={et},tag=owzw.valid,distance=..4,sort=nearest,limit=1]'
    owner_guard=[
      'execute if data entity @s PokemonOwnerId run return 0',
      'execute if data entity @s Pokemon.PokemonOriginalTrainer run return 0',
      'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"PLAYER"}}] run return 0',
      'execute if entity @s[nbt={Pokemon:{PokemonOriginalTrainerType:"NPC"}}] run return 0'] if native else []
    passage=['execute unless loaded ~ ~ ~ run return 0']
    if profile['medium']=='water':
        passage += ['execute unless block ~ ~ ~ minecraft:water run return 0','execute unless block ~ ~1 ~ minecraft:water run return 0']
    else:
        passage += ['execute unless block ~ ~ ~ minecraft:air run return 0','execute unless block ~ ~1 ~ minecraft:air run return 0',f'execute unless block ~ ~-1 ~ minecraft:{floor} run return 0']
    # This function runs positioned at the anchor (never at the pursuing
    # player or the outside specimen). Any living physical visitor blocks
    # placement, including players who never opted into this experiment.
    if historical_replay:
        landing_guard=[]
    else:
        landing_guard=['execute unless function '+NS+':landing_clear run return 0']
        fn('landing_clear',*passage,
           'execute if entity @a[gamemode=!spectator,nbt={DeathTime:0s},nbt=!{Health:0.0f},distance=..2] run return 0',
           f'execute if entity @e[type={et},distance=..2] run return 0',
           'return 1')
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private wildlife test, disabled by default'}})
    for k in ('load','tick'):obj(f'data/minecraft/tags/function/{k}.json',{'replace':False,'values':[NS+':'+k]})
    pair=tuple(f'owzw_u{i}' for i in range(4))
    candidate=tuple(f'owzw_c{i}' for i in range(4))
    fn('load',*[f'scoreboard objectives add {n} dummy' for n in ('owzw_on','owzw_harm','owzw_spawn','owzw_steps','owzw_warn','owzw_prov','owzw_seen','owzw_epoch','owzw_local','owzw_pair',*pair,*candidate)],
       'scoreboard objectives add owzw_death deathCount',
       'scoreboard players set #private owzw_on 0','scoreboard players set #private owzw_harm 0',
       'scoreboard players add #private owzw_spawn 0','scoreboard players add #private owzw_epoch 1','scoreboard players add #private owzw_seen 0')
    fn('tick','execute unless score #build owz_state matches 2 run return 0',
       *([installation_gate] if installation_gate else []),
       'execute unless score #private owzw_on matches 1 run return 0',
       'execute in minecraft:overworld run '+call('tick_world'))
    fn('tick_world','scoreboard players add #private owzw_seen 1','execute if score #private owzw_spawn matches 1.. run scoreboard players remove #private owzw_spawn 1',
       f'tag @e[type={et},tag=owzw.valid] remove owzw.valid',
       f'execute as {entity} at @s run '+call('validate_entity'),
       f'execute if entity @a[{arena},tag=owzw.opt_in,gamemode=adventure,scores={{owz_realm={CODES[profile["realm"]]},owz_entry_safe=..0}}{demand_vitals}] unless entity {entity} if score #private owzw_spawn matches 0 positioned {X} {y} {Z} run '+call('spawn'),
       'execute as @a[tag=owzw.opt_in] at @s run '+call('player'))
    detach=[q.replace('run return 0','run tag @s remove owzw.local') for q in owner_guard]
    proof_pred=f'@s[nbt={{Pokemon:{{Species:"cobblemon:{sp}",PokemonData:["uncatchable"]}}}}]'
    confirm_root=([
       f'execute unless entity {proof_pred} run tag @s remove owzw.local',
       f'execute unless entity {proof_pred} run return 0'] if native else [])
    # Native ordinary battles are not MMO encounters. BattleId is optional root NBT
    # in the pinned 1.8.4 entity serializer. Do not repurpose or move a fighting specimen.
    no_battle = ['execute if data entity @s BattleId run return 0'] if native else []
    # A living entity stays selectable during the native death animation.
    # A corpse must never be valid, leashed or allowed to satisfy a pressure ray.
    alive = ['execute unless entity @s[nbt={DeathTime:0s}] run return 0',
             'execute if entity @s[nbt={Health:0.0f}] run return 0']
    fn('alive',*alive,'return 1')
    fn('validate_entity',*detach,*owner_guard,*confirm_root,*no_battle,*alive,
       f'execute unless entity @s[{arena}] run return run '+call('leash'),
       'tag @s add owzw.valid')
    fn('leash',*([installation_gate] if installation_gate else []),*owner_guard,*confirm_root,*no_battle,*alive,
       f'execute unless loaded {x} {y} {z} run return 0',
       f'execute positioned {X} {y} {Z} run '+call('return_to_anchor'))
    fn('return_to_anchor',*owner_guard,*confirm_root,*no_battle,*alive,*(passage if historical_replay else landing_guard),'tp @s ~ ~ ~','tag @s add owzw.valid')
    if native:
       exact=f'@e[type={et},distance=..1.4,nbt={{Pokemon:{{Species:"cobblemon:{sp}",PokemonData:["uncatchable"]}}}}]'
       fn('native_spawn',['$spawnpokemon $(species) level='+str(profile['level'])+' uncatchable'][0])
       spawn=[*([f'execute if entity @e[type={et},distance=..2] run return 0'] if historical_replay else []),
              f'function {NS}:native_spawn {{species:"{sp}"}}',
              f'execute store result score #new owzw_spawn if entity {exact}',
              'execute unless score #new owzw_spawn matches 1 run return 0',
              f'execute as {exact} run '+call('tag_new')]
       fn('tag_new',*owner_guard,*alive,'tag @s add owzw.local')
    else:
       spawn=['summon minecraft:husk ~ ~ ~ {Tags:["owzw.local"],NoAI:1b,CanPickUpLoot:0b,DeathLootTable:"minecraft:empty"}']
    fn('spawn',*([installation_gate] if installation_gate else []),*(passage if historical_replay else landing_guard),
       'scoreboard players set #private owzw_spawn 900',*spawn,
       f'execute positioned {X} {y} {Z} if entity @e[tag=owzw.local,type={et},distance=..2] run scoreboard players add #private owzw_epoch 1')
    def capture(selector,keys):
       return [f'execute store result score @s {key} run data get entity {selector} UUID[{i}] 1' for i,key in enumerate(keys)]
    def compare(keys,fail):
       return [f'execute unless score @s {held} = @s {seen} run return run '+call(fail)
               for held,seen in zip(pair,keys)]
    safe=[
       'execute if entity @s[nbt={Health:0.0f}] run return run '+call('reset_player'),
       'execute if score @s owzw_death matches 1.. run return run '+call('after_death'),
       'execute unless dimension minecraft:overworld run return run '+call('reset_player'),
       'execute unless entity '+user+' run return run '+call('reset_player'),
       'scoreboard players add @s owzw_seen 0',
       'scoreboard players add @s owzw_seen 1',
       'execute unless score @s owzw_seen = #private owzw_seen run '+call('reset_player'),
       'scoreboard players operation @s owzw_seen = #private owzw_seen',
       'scoreboard players add @s owzw_local 0',
       'execute unless score @s owzw_local = #private owzw_epoch run '+call('reset_player'),
       'scoreboard players operation @s owzw_local = #private owzw_epoch',
       'execute if score @s owzw_prov matches 1.. run scoreboard players remove @s owzw_prov 1']
    if mode=='passive':
       fn('player',*safe)
    else:
       fn('player',*safe,
          f'execute unless entity {tag_window} run return run {call("reset_player")}',
          *(['execute unless score @s owzw_prov matches 1.. run return run '+call('reset_player'),
             'execute unless score @s owzw_pair matches 1 run return run '+call('reset_player')] if mode=='defensive' else
            ['execute unless score @s owzw_pair matches 1 run '+call('pair_target')]),
          *capture(tag_window,candidate),*compare(candidate,'reset_player'),
          'execute unless function '+NS+':visible run return run '+call('forget'),
          'scoreboard players add @s owzw_warn 1',
          'execute if score @s owzw_warn matches 1 run tellraw @s {"text":"Wildlife warning · step back from this animal.","color":"yellow"}',
          'execute if score @s owzw_warn matches 40.. run '+call('pressure'))
       fn('pair_target',
          f'execute store result score @s owzw_steps if entity @e[type={et},tag=owzw.valid,distance=..4]',
          'execute unless score @s owzw_steps matches 1 run return run '+call('reset_player'),
          *capture(tag_window,pair),'scoreboard players set @s owzw_pair 1','return 1')
       fn('pressure','scoreboard players set @s owzw_warn 0',
          'return 0' if warning_only else 'execute unless score #private owzw_harm matches 1 run return 0',
          'execute unless entity '+user+' run return 0',
          'scoreboard players set @s owzw_steps 10',
          f'execute anchored eyes facing entity {tag_window} eyes positioned ^ ^ ^0.5 anchored feet run '+call('ray'))
       close=f'@e[type={et},tag=owzw.valid,distance=..0.65,sort=nearest,limit=1]'
       fn('target_alive', f'execute as {close} run return run {call("alive")}', 'return 0')
       # Do not accrue warning time through obstruction, including on the
       # warning-only pack (whose separate damage ray is never invoked).
       # Sample conservatively from the player eyes to the paired entity's
       # feet using the same limited block traversal as the pressure probe.
       fn('visible','scoreboard players set @s owzw_steps 10',
          f'execute anchored eyes facing entity {tag_window} feet positioned ^ ^ ^0.5 anchored feet run return run '+call('ray_visible'),
          'return 0')
       fn('ray_visible','execute unless loaded ~ ~ ~ run return 0',
          'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
          f'execute if entity {close} run return run '+call('paired_visible'),
          'scoreboard players remove @s owzw_steps 1',
          'execute if score @s owzw_steps matches 1.. positioned ^ ^ ^0.5 run return run '+call('ray_visible'),
          'return 0')
       fn('paired_visible',f'execute unless {call("target_alive")} run return 0',*capture(close,candidate),
          *(f'execute unless score @s {held} = @s {seen} run return 0' for held,seen in zip(pair,candidate)),
          *([f'execute if data entity {close} BattleId run return 0'] if native else []),'return 1')
       fn('ray','execute unless loaded ~ ~ ~ run return 0',
          'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
          f'execute if entity {close} run return run '+call('paired_pulse'),
          'scoreboard players remove @s owzw_steps 1',
          'execute if score @s owzw_steps matches 1.. positioned ^ ^ ^0.5 run '+call('ray'))
       fn('paired_pulse',
          f'execute unless {call("target_alive")} run return 0',
          'execute unless score @s owzw_pair matches 1 run return 0',
          *capture(close,candidate),*compare(candidate,'reset_player'),
          *([f'execute if data entity {close} BattleId run return run '+call('reset_player')] if native else []),
          'return 0' if warning_only else f'damage @s 1 minecraft:mob_attack by {close}')
    fn('forget','scoreboard players set @s owzw_warn 0')
    fn('reset_player',call('forget'),'scoreboard players set @s owzw_prov 0','scoreboard players set @s owzw_pair 0')
    fn('after_death',call('reset_player'),'scoreboard players set @s owzw_death 0')
    if mode=='defensive':
       # The advancement knows the actual victim, unlike its reward function.
       # Match the exact same radius before selecting its unique living stand-in.
       obj(f'data/{NS}/advancement/provoke.json',
           {'criteria':{'near_attack':{'trigger':'minecraft:player_hurt_entity','conditions':{'entity':{'type':et,'distance':{'absolute':{'max':4}},
                       'nbt':'{Tags:["owzw.valid"],DeathTime:0s}'}}}},'rewards':{'function':NS+':provoke'}})
       fn('provoke',f'advancement revoke @s only {NS}:provoke',
          'execute unless score #build owz_state matches 2 run return 0',
          *([installation_gate] if installation_gate else []),
          'execute unless score #private owzw_on matches 1 run return 0',
          'execute unless dimension minecraft:overworld run return 0',
          'execute unless entity '+user+' run return 0',
          *alive,
          f'execute unless entity {tag_window} run return 0',
          'scoreboard players operation @s owzw_local = #private owzw_epoch',
          'scoreboard players operation @s owzw_seen = #private owzw_seen',
          f'execute unless {call("pair_target")} run return 0',
          'scoreboard players set @s owzw_prov 100')
    return data

def export(data,out):
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for n,t in sorted(data.items()):
            z.writestr(ZipInfo(n,date_time=(2026,1,1,0,0,0)),t,compress_type=ZIP_DEFLATED,compresslevel=9)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('catalog','profile','geometry','private-placement','out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args(); raw=a.geometry.read_bytes()
    args=[json.loads(v.read_text()) for v in (a.catalog,a.profile,a.private_placement)]
    export(build(*args,json.loads(raw),hashlib.sha256(raw).hexdigest()),a.out)
