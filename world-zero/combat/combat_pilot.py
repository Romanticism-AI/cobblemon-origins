"""Add an opt-in, vanilla-command Articuno Hunter pilot to a fresh World Zero pack."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

NS='origins_zero'
F='data/'+NS+'/function/'
def j(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def tell(s):return 'tellraw @s '+j({'text':s,'color':'aqua'})
def fncall(s):return 'function '+NS+':combat/'+s
def fail_unless(expr,s):return 'execute unless '+expr+' run return run '+tell(s)
def score(k,v):return f'scoreboard players set @s {k} {v}'

def build(terrain, spec, catalog, *, allow_native=False):
    backend=spec.get('backend')
    if backend=='vanilla_training':
        entity_type='minecraft:stray'
        name='Moraine Watcher (training)'
    elif backend=='cobblemon_experimental' and allow_native:
        species=spec.get('species')
        record=next((r for r in catalog['registry'] if str(r.get('species')).lower()==species),{})
        if species not in ('swinub','sneasel','snorunt') or 'Articuno' not in record.get('realms',[]):
            raise ValueError('Native test species must be an explicit Articuno base species')
        entity_type='cobblemon:pokemon'
        name=record['species']+' (experimental)'
    else:
        raise ValueError('Explicit vanilla_training backend or --allow-native with cobblemon_experimental required')
    identity=next((x for x in catalog['registry'] if x['id']==spec['family']),{})
    assert (identity.get('species'),identity.get('class'),identity.get('approval'))==('Pidgey','Hunter','user_approved')
    assert 'Articuno' in identity['realms'] and terrain['realms']['articuno']['status']=='built'
    assert any('F004' in n and 'Keen Eye' in n and 'Quick Attack' in n for n in catalog['approvedNotes'])
    site=spec.get('site','Frostpine Hollow')
    assert isinstance(site,str) and 1<=len(site)<=48
    a,b,c,d,e,h=spec['bounds']
    x,y,z=spec['foe']
    assert a+4<=x<=d-4 and b+1<=y<=e and c+4<=z<=h-4
    assert c>=terrain['realms']['articuno']['anchor'][2]+70
    assert 0<=a<d<terrain['width'] and 0<=c<h<terrain['depth']
    overlay={(i,k,l):s for i,k,l,s in terrain['blocks']}
    def block(i,k,l):
        if (i,k,l) in overlay:return overlay[i,k,l]
        sy,mat,w=terrain['terrain'][l][i]
        return mat if k==sy else 'stone' if k<sy else 'water' if w is not None and k<=w else 'air'
    floors='stone tuff andesite polished_andesite cobblestone grass_block dirt coarse_dirt podzol gravel snow_block packed_mud dirt_path'.split()
    walk=['air','cave_air','void_air','short_grass','fern','snow']
    for i in range(x-1,x+2):
        for k in range(z-1,z+2):
            candidates=(y,) if (i,k)==(x,z) else (y,y-1,y+1)
            assert any(block(i,feet-1,k) in floors and all(block(i,feet+n,k) in walk for n in (0,1,2))
                       for feet in candidates), (i,y,k)
    # Advancement rewards and command functions only. No migration or existing save writes.
    data={'pack.mcmeta':j({'pack':{'pack_format':48,'description':'Stillwing | Articuno Combat Pilot'}})}
    def entry(name,lines): data[F+'combat/'+name+'.mcfunction']='\n'.join(lines)+'\n'
    def hook(name,lines):
        entry(name,lines)
        data[f'data/minecraft/tags/function/{name}.json']=j({'replace':False,'values':[NS+':combat/'+name]})
    def gate(s):return 'execute if score #build owz_state matches 2 '+s
    box=f'x={a},y={b},z={c},dx={d-a},dy={e-b},dz={h-c}'
    field_score='owz_realm=1,owzc_class=1,owz_entry_safe=..0'
    player=f'@a[{box},gamemode=adventure,scores={{{field_score}}}]'
    foe=f'@e[type={entity_type},tag=owzc.foe,{box}]'
    inner=f'x={a+1},y={b},z={c+1},dx={d-a-2},dy={e-b},dz={h-c-2}'
    want=f'entity @s[{box},gamemode=adventure,scores={{{field_score}}}]'
    hook('load',['scoreboard objectives add '+k+' '+o for k,o in (
        ('owzc_input','trigger'),('owzc_class','dummy'),('owzc_bond','dummy'),('owzc_level','dummy'),
        ('owzc_xp','dummy'),('owzc_cd','dummy'),('owzc_at','dummy'),('owzc_steps','dummy'),
        ('owzc_run','dummy'),('owzc_aux','dummy'),('owzc_reward','dummy'),('owzc_epoch','dummy'))]+['scoreboard players add #field owzc_cd 0','scoreboard players add #field owzc_at 0','scoreboard players add #field owzc_epoch 0','scoreboard players add #claimed owzc_epoch 0'])
    hook('tick',[gate(f'in minecraft:overworld run {fncall("tick_ready")}')])
    entry('tick_ready',[
        'scoreboard players add #field owzc_at 1',
        'scoreboard players add @a[scores={owz_realm=1}] owzc_class 0',
        'scoreboard players enable @a[scores={owz_realm=1}] owzc_input',
        'scoreboard players remove @a[scores={owzc_cd=1..}] owzc_cd 1',
        'execute if score #field owzc_cd matches 1.. run scoreboard players remove #field owzc_cd 1',
        f'execute as @a[scores={{owzc_input=1..,owz_realm=1}},gamemode=adventure] at @s run {fncall("dispatch")}',
        f'execute as @a[tag=owzc.queued] if score @s owzc_at < #field owzc_at run tag @s remove owzc.queued',
        f'execute as @a[tag=owzc.queued] if score @s owzc_at = #field owzc_at at @s run {fncall("resolve")}',
        f'execute as @e[type={entity_type},tag=owzc.foe] at @s unless entity @s[{box}] run kill @s',
        f'execute if entity {player} unless entity {foe} if score #field owzc_cd matches 0 positioned {x+.5} {y} {z+.5} run {fncall("spawn")}'])
    entry('dispatch',[
        'scoreboard players operation @s owzc_aux = @s owzc_input',score('owzc_input',0),
        *[f'execute if score @s owzc_aux matches {n} run return run {fncall(key)}' for n,key in [(1,'menu'),(2,'enroll'),(3,'queue'),(4,'reward')]],
        tell('Trail Desk: 1 menú · 2 unirse a la prueba Hunter · 3 Quick Attack · 4 cerrar parte.')])
    rx,ry,rz=spec['desk']
    desk=f'entity @s[x={rx+.5},y={ry},z={rz+.5},distance=..4,scores={{owz_realm=1}},gamemode=adventure]'
    entry('menu',[tell(site+' · Hunter/Pidgey. /trigger owzc_input set 2 en Trail Desk; /trigger owzc_input set 3 en el campo cuando alcances nivel 2. Al nivel 3 vuelve al escritorio con /trigger owzc_input set 4.'),
            'tellraw @s '+j(['Nivel ',{'score':{'name':'@s','objective':'owzc_level'}},' · victorias ',{'score':{'name':'@s','objective':'owzc_xp'}}])])
    entry('enroll',[fail_unless(desk,'Ve al Trail Desk.'),'execute if score @s owzp_class matches 1..6 run return run '+tell('Tu perfil de clases ya está activo; prueba Hunter en un perfil nuevo.'),fail_unless('score @s owzc_class matches 0','Ya elegiste la clase piloto.'),score('owzc_class',1),score('owzc_level',1),score('owzc_xp',0),score('owzc_bond',0),score('owzc_reward',0),tell('Hunter inscrito. El primer Watcher de práctica habilita el Bond de Pidgey. Puedes golpear con el ataque básico de Minecraft.')])
    if backend=='cobblemon_experimental':
        exact='@e[type=cobblemon:pokemon,distance=..1.4,nbt={Pokemon:{Species:"cobblemon:'+species+'",PokemonData:["uncatchable"]}}]'
        # No retagging existing wild/captured Pokémon; the macro remains deferred to runtime registry load.
        summon=['execute if entity @e[type=cobblemon:pokemon,distance=..2.0] run return 0',
                'scoreboard players set #field owzc_cd 200',
                f'function {NS}:combat/native_spawn {{species:"{species}"}}',
                f'execute store result score #new owzc_aux if entity {exact}',
                'execute unless score #new owzc_aux matches 1 run return 0',
                f'execute as {exact} unless data entity @s PokemonOwnerId unless data entity @s Pokemon.PokemonOriginalTrainer unless entity @s[nbt={{Pokemon:{{PokemonOriginalTrainerType:"PLAYER"}}}}] unless entity @s[nbt={{Pokemon:{{PokemonOriginalTrainerType:"NPC"}}}}] run tag @s add owzc.foe',
                'execute unless entity @e[tag=owzc.foe,type=cobblemon:pokemon,distance=..1.4] run return 0']
        entry('native_spawn',['$spawnpokemon $(species) level=3 uncatchable'])
    else:
        summon=['summon minecraft:stray ~ ~ ~ {Tags:["owzc.foe"],CustomName:\'{"text":"Moraine Watcher (training)"}\',CustomNameVisible:1b,PersistenceRequired:1b,CanPickUpLoot:0b,DeathLootTable:"minecraft:empty",HandItems:[{},{}],Health:12.0f,attributes:[{id:"minecraft:generic.max_health",base:12.0},{id:"minecraft:generic.attack_damage",base:2.0},{id:"minecraft:generic.follow_range",base:12.0}]}']
    entry('spawn',[f'execute unless loaded ~ ~ ~ run return 0',
        'execute unless block ~ ~ ~ minecraft:air run return 0','execute unless block ~ ~1 ~ minecraft:air run return 0',
        f'execute unless block ~ ~-1 ~ minecraft:{block(x,y-1,z)} run return 0',
        *summon,
        'scoreboard players set #field owzc_cd 200',
        'scoreboard players add #field owzc_epoch 1'])
    data['data/'+NS+'/advancement/combat/watcher.json']=j({'criteria':{'kill':{'trigger':'minecraft:player_killed_entity','conditions':{'entity':{'type':entity_type,'nbt':'{Tags:["owzc.foe"]}','location':{'dimension':'minecraft:overworld','position':{'x':{'min':a,'max':d},'y':{'min':b,'max':e},'z':{'min':c,'max':h}}}}}}},'rewards':{'function':NS+':combat/victory'}})
    entry('victory',[f'advancement revoke @s only {NS}:combat/watcher',
        f'execute unless score #build owz_state matches 2 run return 0',
        'execute unless dimension minecraft:overworld run return 0',
        f'execute unless {want} run return 0',
        'execute unless score #field owzc_epoch > #claimed owzc_epoch run return 0',
        'scoreboard players operation #claimed owzc_epoch = #field owzc_epoch',
        'execute if score @s owzc_level matches 3.. run return 0',
        'scoreboard players add @s owzc_xp 1',
        'execute if score @s owzc_xp matches 1 run '+score('owzc_level',2),
        'execute if score @s owzc_xp matches 1 run '+score('owzc_bond',1),
        'execute if score @s owzc_xp matches 1 run '+tell('Nivel 2 · Pidgey Bond habilitado: /trigger owzc_input set 3.'),
        'execute if score @s owzc_xp matches 3 run '+score('owzc_level',3),
        'execute if score @s owzc_xp matches 3 run '+tell('Nivel 3 · Vuelve al Trail Desk para cerrar el parte.')])
    entry('reward',[fail_unless(desk,'Ve al Trail Desk.'),fail_unless('score @s owzc_level matches 3..','Completa las tres derrotas del piloto.'),
        fail_unless('score @s owzc_reward matches 0','Parte ya cerrado.'),
        score('owzc_reward',1), 'tag @s add owzc.moraine_complete',
        tell('Parte de '+site+' registrado una sola vez. Sin botín monetario repetible.')])
    use=['execute unless dimension minecraft:overworld run return 0',
         fail_unless(want,'Quick Attack está habilitado solo dentro de '+site+'.'),
         fail_unless('score @s owzc_bond matches 1','Necesitas el Bond de Pidgey de nivel 2.'),
         fail_unless('score @s owzc_cd matches 0','Quick Attack se está recuperando.')]
    entry('queue',use+['execute if entity @s[tag=owzc.queued] run return 0',
        'scoreboard players operation @s owzc_at = #field owzc_at','scoreboard players add @s owzc_at 5','tag @s add owzc.queued',tell('Quick Attack · Preparando 0,25 s.')])
    entry('resolve',['tag @s remove owzc.queued','execute unless entity @s[nbt=!{Health:0.0f}] run return 0',*use,
        score('owzc_steps',16),score('owzc_run',0),f'tag {foe} remove owzc.hit',
        'execute rotated ~ 0 positioned ^ ^ ^0.25 run '+fncall('step'),
        fail_unless('score @s owzc_run matches 1','No hay espacio despejado para Quick Attack.'),
        score('owzc_cd',160),'tag @s add owzc.caster',
        f'execute as @e[type={entity_type},tag=owzc.hit,{box}] at @s run damage @s 4 minecraft:player_attack by @a[tag=owzc.caster,limit=1]',
        'tag @s remove owzc.caster',f'tag {foe} remove owzc.hit',tell('Quick Attack · Recarga base 8 s.')])
    data['data/'+NS+'/tags/block/combat_air.json']=j({'values':['minecraft:'+s for s in walk[:3]]})
    data['data/'+NS+'/tags/block/combat_floor.json']=j({'values':['minecraft:'+s for s in floors]})
    entry('step',[
        f'execute unless entity @s[{inner}] run return 0',
        # Each sample validates projected feet as well as the player's starting bounds.
        f'execute unless entity @s[distance=..0.26] run return 0',
        'execute unless loaded ~ ~ ~ run return 0',
        *[f'execute unless block {dx} {dy} {dz} #{NS}:combat_air run return 0'
          for dx,dz in [('~','~'),('~-.3','~-.3'),('~-.3','~.3'),('~.3','~-.3'),('~.3','~.3')] for dy in ('~','~1','~1.8')],
        f'execute unless block ~ ~-1 ~ #{NS}:combat_floor run return 0',
        'tp @s ~ ~ ~',score('owzc_run',1),
        f'tag @e[type={entity_type},tag=owzc.foe,distance=..0.6] add owzc.hit',
        'scoreboard players remove @s owzc_steps 1',
        f'execute if score @s owzc_steps matches 1.. positioned ^ ^ ^0.25 run {fncall("step")}'])
    return data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('geometry','manifest','catalog','out'):p.add_argument('--'+x,type=Path,required=True)
    p.add_argument('--allow-native',action='store_true',help='Enable unverified native Cobblemon experimental hook')
    a=p.parse_args()
    specs=[json.loads(k.read_text()) for k in (a.geometry,a.manifest,a.catalog)]
    data=build(*specs,allow_native=a.allow_native)
    with ZipFile(a.out,'w',ZIP_DEFLATED) as z:
        for k,v in sorted(data.items()):z.writestr(k,v)
    print('Articuno pilot data pack:',a.out,'(',len(data),'new records )')
if __name__=='__main__':main()
