"""Compile the playable Minecraft 1.21.1 datapack. No JVM extension or plugin."""
import json
from zipfile import ZipFile, ZIP_DEFLATED

from cosmetics import ROOT, BUILD, rows, designs, trims, slot
from models import template

classes='Warrior Rogue Hunter Mage Priest'.split()
realms=['articuno','zapdos','moltres']
families={f['id']:f for f in rows('families')}
artists={a['family']:int(a['series']) for a in rows('art')}
species={t['species']:t for t in rows('species')}
items={d['id']:d for d in designs()}
elements=sorted({e for f in families.values() for e in f['types'].split(',')})
stage_ii=rows('alpha_bond_roots')
assert len(stage_ii)==90 and [r['id'] for r in stage_ii]==[f'F{i:03d}' for i in range(1,91)]
ROOT_SPECIES={r['species'] for r in stage_ii}
assert len(ROOT_SPECIES)==90
PLAYABLE_BONDS=ROOT_SPECIES & species.keys()
functions={}
def fn(name,*lines):
    assert name not in functions
    functions[name]=[line for line in lines if line]

def say(msg,color='gold'):
    return 'tellraw @s '+json.dumps(dict(text=msg,color=color),ensure_ascii=False)

def button(label,n,hint=''):
    return dict(text=' ['+label+'] ',color='aqua',clickEvent=dict(action='run_command',value='/trigger origins set '+str(n)),
                hoverEvent=dict(action='show_text',contents=hint or label))
def menu(*parts):
    return 'tellraw @s '+json.dumps(['',*parts],ensure_ascii=False)
def score(key):
    return dict(score=dict(name='@s',objective='or.'+key),color='yellow')
def put(key,n):
    return f'scoreboard players set @s or.{key} {n}'
def roll(key,lo,hi):
    assert lo<=hi
    if lo==hi:return put(key,lo)
    return f'execute store result score @s or.{key} run random value {lo}..{hi}'
def test(key,n,cmd):
    return f'execute if score @s or.{key} matches {n} run '+cmd
def guard(condition,msg):
    return 'execute unless '+condition+' run return run '+say(msg,'red')
def call(path):
    return 'function origins:'+path
def save(path,key):
    return f'execute store result storage origins:tmp args.{path} int 1 run scoreboard players get @s or.{key}'
def dynamic(path):
    return call(path)+' with storage origins:tmp args'
def sid(f,s):
    return artists[f['id']]*10+1+f['stages'].split(',').index(s)

def setup():
    counters=['cd'+str(i) for i in range(1,6)]+['swing']
    shared='seq hits lock respawn hp id roll temp ready life prev hand clock'.split()
    profile='class realm lv ore xp bond cap study mate family perfect type seed path tune uuid0 uuid1 uuid2 uuid3 v1 v2 v3 v4'.split()
    fn('load','scoreboard objectives add origins trigger',
       *('scoreboard objectives add or.'+k+' dummy' for k in shared+profile+counters),
       'scoreboard players add #next or.seq 0',
       'scoreboard players set #four or.temp 4','scoreboard players set #ten or.temp 10')
    fn('bar/toggle','execute if entity @s[tag=or.bar] run return run function origins:bar/off',
       'execute store result score @s or.prev run data get entity @s SelectedItemSlot',
       'tag @s add or.bar',say('Barra activa · Agáchate y cambia a una ranura de 1 a 5.'))
    fn('bar/off','tag @s remove or.bar',say('Barra desactivada.'))
    fn('bar/change','execute store result score @s or.hand run data get entity @s SelectedItemSlot',
       'execute unless score @s or.hand = @s or.prev if score @s or.hand matches 0..4 if predicate origins:sneaking run function origins:bar/use',
       'scoreboard players operation @s or.prev = @s or.hand')
    fn('bar/use','scoreboard players operation @s or.temp = @s or.hand','scoreboard players add @s or.temp 41',call('cast'))
    fn('bar/display', 'title @s actionbar '+json.dumps(['',{'text':'Nv. ','color':'gold'},score('lv'),'    ◇ ',score('bond'),'%     ',*[v for i in range(1,6) for v in [dict(text='   '+str(i)+' · ',color='aqua'),score('cd'+str(i))]],' ticks'],ensure_ascii=False))
    fn('tick','execute as @a[tag=!or.init] run function origins:join',
       'execute as @a[tag=!or.alpha_root_v1] run function origins:bond/migrate',
       'execute as @a[scores={origins=1..},gamemode=!spectator] at @s run function origins:menu',
       'scoreboard players set @a[scores={origins=..-1}] origins 0',
       'scoreboard players enable @a origins',
       'execute as @a[tag=or.bar,gamemode=!spectator] at @s run function origins:bar/change',
       'scoreboard players add #hud or.clock 1',
       'execute if score #hud or.clock matches 5.. as @a[tag=or.bar,gamemode=!spectator] run function origins:bar/display',
       'execute if score #hud or.clock matches 5.. run scoreboard players set #hud or.clock 0',
       *('scoreboard players remove @a[scores={or.'+k+'=1..}] or.'+k+' 1' for k in counters),
       'execute as @e[type=interaction,tag=or.vein] at @s run function origins:mine/tick',
       'execute as @e[type=marker,tag=or.home] at @s run function origins:home/tick')
    fn('join','scoreboard players set @s origins 0',*(put(k,0) for k in profile+counters),
       'scoreboard players add #next or.seq 1','scoreboard players operation @s or.id = #next or.seq',
       'tag @s add or.init',menu('ORIGINS  ·  ',button('Elige tu reino y clase',1)))
    fn('menu','scoreboard players operation @s or.temp = @s origins','scoreboard players set @s origins 0',
       test('class',0,'return run function origins:rite'),
       test('temp',2,call('observe')),test('temp',3,call('observe')),
       test('temp',4,menu('¿Liberar tu vínculo y su senda?',button('Confirmar',7),button('Cancelar',1))),test('temp',5,call('tree')),
       test('temp',6,call('bar/toggle')),test('temp',7,call('release')),
       test('temp','41..45',call('cast')),test('temp','51..58',call('choose')),
       test('temp','71..72',call('branch')),
       test('temp',73,call('evolve')),test('temp',74,call('reset')),
       test('temp','1',call('guide')))
    fn('guide',menu('ORIGINS  ·  Nv. ',score('lv'),'    Cobre ',score('ore'),'    Vínculo ',score('bond'),' / ',score('cap'),'%'),
       menu(button('Estudiar',2),button('Pactar',3),button('Liberar vínculo',4,'Pierdes el vínculo activo y su senda')),
       menu(button('Habilidades',5),button('Barra',6),*[button(str(i),40+i) for i in range(1,6)]),
       menu(button('Catálogo',97),button('Sintonía',89)),
       menu(button('Acabado',171),button('Reparar',119)),
       menu(button('Alba',71),button('Ocaso',72),button('Reasignar',74,'Borra las variantes por 6 de cobre')),
       say('Golpea una veta con el pico. Estudia un ejemplar a 4 bloques o menos. /trigger origins vuelve a abrir este menú.','gray'))
    fn('reset',guard('score @s or.ore matches 6..','Necesitas 6 de cobre.'),'scoreboard players remove @s or.ore 6',
       *(put('v'+str(i),0) for i in range(1,5)),call('tree'))
    rite=[]
    for i,realm in enumerate(realms,1):
        for j,role in enumerate(classes,1):
            name='rite/'+realm+'/'+role.lower()
            rite.append(test('temp',i*10+j,'return run '+call(name)))
            eligible=[f for f in families.values() if f['class']==role
                      and (f['realms']=='all' or realm in f['realms'].split(','))
                      and any(s in PLAYABLE_BONDS for s in f['stages'].split(','))]
            assert eligible,(role,realm)
            fn(name,put('class',j),put('realm',i),put('lv',1),
               'execute store result score @s or.seed run random value 0..999999',
               roll('roll',1,len(eligible)),
               *(test('roll',k,call('affinity/'+f['id'])) for k,f in enumerate(eligible,1)),
               say(realm.title()+' · '+role+' · Tu primera extracción abre el pacto.'),call('guide'))
        rite.append(menu(realm.title()+' ',*[button(role,10*i+j) for j,role in enumerate(classes,1)]))
    fn('rite',say('Elige una sola vez tu reino y tu clase.'),*rite)
    bond_fields='mate family bond cap path uuid0 uuid1 uuid2 uuid3 attuned tune'.split()
    fn('release',*(put(k,0) for k in bond_fields),say('Vínculo liberado. Conservas tu estudio y tu equipo.'))
    allowed=sorted(sid(f,s) for f in families.values() for s in f['stages'].split(',') if s in PLAYABLE_BONDS)
    # Preserve allowed active UUIDs. Never recycle an old evolved bond as an invented base specimen.
    fn('bond/migrate',
       'tag @s add or.alpha_root_v1',
       'execute unless score @s or.mate matches 1.. run return 0',
       *(test('mate',n,'return 0') for n in allowed),call('bond/retire'))
    fn('bond/retire',*(put(k,0) for k in bond_fields),
       say('Tu pacto anterior no es válido en Alpha I. Conservas nivel, estudio y equipo; puedes pactar con una forma base disponible.','yellow'))
    fn('branch',guard('score @s or.bond matches 25..','Necesitas 25% de vínculo.'),
       guard('score @s or.path matches 0','Ya elegiste una senda para este vínculo.'),
       test('temp',71,put('path',1)),test('temp',72,put('path',2)),call('tree'))

def mining():
    node='@e[type=interaction,tag=or.hit,limit=1,distance=..5]'
    fn('admin/vein','execute align xyz positioned ~0.5 ~ ~0.5 if block ~ ~ ~ minecraft:copper_ore unless entity @e[type=interaction,tag=or.vein,distance=..0.6] run summon interaction ~ ~ ~ {Tags:["or.vein"],width:1.04f,height:1.04f,response:1b}')
    fn('mine/tick',test('respawn','1..','scoreboard players remove @s or.respawn 1'),
       test('respawn',0,call('mine/restore')),test('lock','1..','scoreboard players remove @s or.lock 1'),
       test('lock',0,put('hits',0)),
       'execute if data entity @s attack run function origins:mine/hit')
    fn('mine/restore','execute if block ~ ~ ~ stone run setblock ~ ~ ~ copper_ore','scoreboard players reset @s or.respawn')
    fn('mine/hit','tag @s add or.hit',
       'execute if block ~ ~ ~ copper_ore on attacker if entity @s[type=player,gamemode=!spectator,distance=..4.5,scores={or.lv=1..,or.swing=0}] if items entity @s weapon.mainhand #minecraft:pickaxes run function origins:mine/strike',
       'tag @s remove or.hit','data remove entity @s attack')
    fn('mine/strike',f'execute if score {node} or.lock matches 1.. unless score {node} or.id = @s or.id run return run '+say('Veta reservada.','red'),
       put('swing',10),f'scoreboard players operation {node} or.id = @s or.id',
       f'scoreboard players set {node} or.lock 60',f'scoreboard players add {node} or.hits 1',
       'particle minecraft:crit ~ ~1 ~ 0.2 0.2 0.2 0.1 5',
       f'execute if score {node} or.hits matches 3.. run function origins:mine/pay')
    fn('progress','scoreboard players add @s or.xp 1',
       *(test('xp',n,put('lv',i+2)) for i,n in enumerate([1,3,6,10,15,21,28,36,45])),
       test('mate','1..','scoreboard players add @s or.bond 5'),
       'scoreboard players operation @s or.bond < @s or.cap')
    fn('victory','advancement revoke @s only origins:victory',test('lv','1..',call('progress')))
    fn('mine/pay',f'execute as {node} at @s run function origins:mine/drain',
       'execute store result score @s or.roll run random value 1..2',
       'scoreboard players operation @s or.ore += @s or.roll',
       test('lv','5..','scoreboard players add @s or.ore 1'),
       'execute if items entity @s weapon.mainhand diamond_pickaxe run scoreboard players add @s or.ore 1',
       call('progress'),
       menu('Cobre acumulado ',score('ore'),'  ·  Nivel ',score('lv'),'  ·  Vínculo ',score('bond'),'%',button('Guía',1)))
    fn('mine/drain','setblock ~ ~ ~ stone',put('respawn',600),put('lock',0),put('hits',0))

def encounters():
    # Only an explicit, uncatchable encounter created by an operator is eligible.
    wild='@e[type=cobblemon:pokemon,tag=or.wild,tag=!or.bound,nbt={Pokemon:{PokemonOriginalTrainerType:"NONE",PokemonData:["uncatchable"]}},sort=nearest,distance=..4,limit=1]'
    mob='@e[type=cobblemon:pokemon,tag=or.focus,distance=..4,limit=1]'
    fn('observe',guard('entity '+wild,'Acércate a un ejemplar libre de un hábitat de ORIGINS.'),
       f'tag {wild} add or.focus',
       f'data modify storage origins:tmp args.name set string entity {mob} Pokemon.Species 10',
       dynamic('lookup'),f'tag {mob} remove or.focus')
    fn('lookup','$function origins:study/$(name)')
    fn('home/tick',test('respawn','1..','scoreboard players remove @s or.respawn 1'),
       test('respawn',0,call('home/check')))
    fn('home/check',put('respawn',600),
       'execute unless entity @e[type=cobblemon:pokemon,tag=or.wild,tag=!or.bound,distance=..12] unless entity @e[type=cobblemon:pokemon,distance=..2] if entity @a[distance=..40] run function origins:home/spawn with entity @s data')
    fn('home/spawn','$spawnpokemon $(name) level=5 uncatchable',
       '$tag @e[type=cobblemon:pokemon,distance=..1.3,sort=nearest,limit=1,nbt={Pokemon:{Species:"cobblemon:$(name)",PokemonData:["uncatchable"],PokemonOriginalTrainerType:"NONE"}}] add or.wild')
    fn('evolve',say('Los vínculos no evolucionan durante Alpha I.','yellow'))
    for f in families.values():
        fam=f['id']
        group=artists[fam]
        stages=f['stages'].split(',')
        types=[elements.index(e)+1 for e in f['types'].split(',')]
        stage_ii_base=next((s for s in stages if s in PLAYABLE_BONDS),None)
        if f['class']!='-' and stage_ii_base is not None:
            fn('affinity/'+fam,
               put('perfect',sid(f,stage_ii_base)),
               roll('roll',1,len(types)),
               *(test('roll',i,put('type',t)) for i,t in enumerate(types,1)))
        for i,s in enumerate(stages,1):
            n=sid(f,s)
            if s in f['wild'].split(','):
                fn('admin/habitat/'+s.lower(),
                   'execute unless entity @e[type=marker,tag=or.home,distance=..12] run summon marker ~ ~ ~ {Tags:["or.home","or.new"],data:{name:"'+s.lower()+'"}}',
                   'execute as @e[type=marker,tag=or.new,distance=..1] run scoreboard players set @s or.respawn 1',
                   'tag @e[type=marker,tag=or.new,distance=..1] remove or.new')
                study=[]
                if f['realms']!='all':
                    study.append('execute '+' '.join('unless score @s or.realm matches '+str(realms.index(r)+1) for r in f['realms'].split(','))+' run return run '+say('Este hábitat pertenece a otro reino.','red'))
                study.extend([put('study',group*10+1),say(s+' · '+f['material']+' · '+f['habitat'],'aqua')])
                if s in PLAYABLE_BONDS:
                    study.extend([test('temp',2,'return run '+menu('Familia '+stages[0]+' · '+f['signature'],button('Confirmar pacto con el más cercano',3))),
                       guard('score @s or.lv matches 2..','Necesitas nivel 2.'),
                       guard('score @s or.mate matches 0','Ya tienes un vínculo activo.'),
                       call('cap/'+str(n)),guard('score @s or.cap matches 1..','Sin afinidad. Conservas el estudio.'),
                       *(f'execute store result score @s or.uuid{j} run data get entity {mob} Pokemon.UUID[{j}]' for j in range(4)),
                       put('mate',n),put('family',group),put('bond',10),put('path',0),
                       'tag '+mob+' add or.bound','tag '+mob+' remove or.wild',
                       menu(s+' · Vínculo inicial 10% · Tope ',score('cap'),'%',button('Catálogo',97))])
                else: study.append(say('Sin pacto disponible en Alpha I. Estudio registrado.'))
                fn('study/'+s.lower(),*study)
            if s not in species: continue
            fn('cap/'+str(n),put('cap',0),put('ready',0),
               test('class',classes.index(f['class'])+1,'scoreboard players add @s or.ready 1'),
               *(test('type',t,'scoreboard players add @s or.ready 1') for t in types),
               'scoreboard players operation @s or.roll = @s or.seed',f'scoreboard players add @s or.roll {n*13}',
               'scoreboard players operation @s or.roll %= #four or.temp',
               test('ready',1,put('cap',62)),test('ready',1,test('roll',0,put('cap',94))),
               test('ready',2,put('cap',94)),test('perfect',n,put('cap',100)))
            # Keep the generated IDs for compatibility; no binding upgrade is possible.
            fn('next/'+str(n),call('evolve'))

def build():
    BUILD.mkdir(exist_ok=True)
    setup()
    mining()
    encounters()

    from skills import combat
    combat(fn,say,menu,button,score,put,test,guard,call,save,dynamic,sid,classes,artists,families,species)
    from field import integrate,write_advancements
    integrate()
    from commissions import collection
    collection()
    from finishing import quality,modifiers
    quality()
    from discovery import discovery
    discovery()
    from fishing import fish,awards
    fish()
    from talents import allocate
    allocate()
    from bond_rules import install_prototypes
    install_prototypes(fn,say,menu,button,put,test,guard,call,sid,functions,families,PLAYABLE_BONDS)
    with ZipFile(BUILD/'ORIGINS-Data.zip','w',ZIP_DEFLATED) as pack:
        pack.writestr('pack.mcmeta',json.dumps(dict(pack=dict(pack_format=48,description='ORIGINS · Cobblemon 1.21.1'),
            filter=dict(block=[dict(namespace='cobblemon',path=path) for path in
                [r'recipe/(?!iron_ball|light_ball|smoke_ball).*_ball[.]json',r'worldgen/structure_set/.*[.]json']]))))
        # Ordinary casts return drifting plants. Only profession nodes pay ranked goods.
        for table in ('gameplay/fishing','gameplay/fishing/fish'):
            pack.writestr('data/minecraft/loot_table/'+table+'.json',json.dumps(dict(type='minecraft:fishing',
                pools=[dict(rolls=1,entries=[dict(type='minecraft:item',name='minecraft:'+id,weight=w)
                   for id,w in (('kelp',6),('seagrass',3),('lily_pad',1))])])))
        trims(pack)
        write_advancements(pack)
        modifiers(pack)
        awards(pack)
        pack.writestr('data/origins/item_modifier/repair.json',json.dumps(dict(function='minecraft:set_damage',damage=1.0,add=False)))
        pack.writestr('data/origins/predicate/burning.json',json.dumps(dict(condition='minecraft:entity_properties',entity='this',predicate=dict(flags=dict(is_on_fire=True)))))
        for tag in ('load','tick'):
            pack.writestr(f'data/minecraft/tags/function/{tag}.json',json.dumps(dict(values=['origins:'+tag])))
        pack.writestr('data/origins/predicate/target.json',json.dumps(dict(condition='minecraft:any_of',terms=[
            dict(condition='minecraft:entity_properties',entity='this',predicate=dict(type='#origins:hostiles')),
            dict(condition='minecraft:entity_properties',entity='this',predicate=dict(type='cobblemon:pokemon',nbt='{Tags:["or.champion"]}')),
            dict(condition='minecraft:entity_properties',entity='this',predicate=dict(type='cobblemon:pokemon',nbt='{Tags:["or.wild"],Pokemon:{PokemonOriginalTrainerType:"NONE",PokemonData:["uncatchable"]}}'))])))
        pack.writestr('data/origins/predicate/sneaking.json',json.dumps(dict(condition='minecraft:entity_properties',entity='this',predicate=dict(flags=dict(is_sneaking=True)))))
        pack.writestr('data/origins/tags/block/dash_air.json',json.dumps(dict(values=['minecraft:air','minecraft:cave_air','minecraft:void_air'])))
        pack.writestr('data/origins/tags/block/passable.json',json.dumps(dict(values=['minecraft:'+b for b in 'air cave_air water short_grass tall_grass fern snow'.split()])))
        pack.writestr('data/origins/tags/entity_type/hostiles.json',json.dumps(dict(values=['minecraft:'+id for id in
            'zombie zombie_villager drowned husk skeleton stray bogged spider cave_spider pillager vindicator evoker vex witch ravager creeper silverfish slime magma_cube blaze endermite phantom wither_skeleton hoglin zoglin guardian elder_guardian'.split()])))
        pack.writestr('data/origins/advancement/victory.json',json.dumps(dict(
            criteria=dict(win=dict(trigger='minecraft:player_killed_entity',conditions=dict(entity=dict(type='#origins:hostiles')))),
            rewards=dict(function='origins:victory'))))
        for name,lines in functions.items():
            pack.writestr('data/origins/function/'+name+'.mcfunction','\n'.join(lines)+'\n')
    print('Datapack:',len(functions),'functions,',len(items),'items')

if __name__=='__main__':
    from server import build as compile_datapack
    compile_datapack()
