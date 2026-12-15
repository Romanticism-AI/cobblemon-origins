"""Server encounters for the three courts. Only marked specimens can award materials."""
from economy import *
from server import families,artists,roll
def encounters():
    # Cobblemon resolves species at parse time. Defer parsing until registries are live.
    fn('encounter/spawn','$spawnpokemon $(species) level=$(level) uncatchable')
    def spawn(name,level):
        return f'function origins:encounter/spawn {{species:"{name}",level:{level}}}'
    fn('habitat/turn',test('respawn','1..','scoreboard players remove @s or.respawn 1'),
       'execute if entity @s[tag=or.day] if score #day or.clock matches 12000.. run return 0',
       'execute if entity @s[tag=or.night] if score #day or.clock matches ..11999 run return 0',
       'execute unless score @s or.respawn matches 1.. if entity @a[distance=..38] run function origins:habitat/spawn with entity @s data')
    fn('habitat/spawn',put('respawn',800),'execute if entity @s[tag=or.pack] run '+put('respawn',440),'$function origins:pack/$(family)')
    for f in FAMS:
        name=f['id']
        choices=f['wild'].split(',')
        size=2 if HOME[name] in ('mine','deep','den') else 1
        orders=[f'execute unless entity @s[tag=or.pack] if entity @e[type=cobblemon:pokemon,tag=or.{name},tag=!or.bound,distance=..36] run return 0',
                f'execute if entity @s[tag=or.pack] if entity @e[type=cobblemon:pokemon,tag=or.{name},tag=!or.bound,distance=..14] run return 0',
                f'execute if entity @s[tag=or.pack] store result score @s or.count if entity @e[type=cobblemon:pokemon,tag=or.{name},tag=!or.bound,distance=..42]',
                'execute if entity @s[tag=or.pack,scores={or.count=3..}] run return 0',
                roll('roll',1,len(choices))]
        for j,s in enumerate(choices,1):
            orders.append(test('roll',j,call('birth/'+s.lower())))
            target='@e[type=cobblemon:pokemon,distance=..1.4,tag=!or.wild,tag=!or.champion,tag=!or.bound,sort=nearest,limit=1,nbt={Pokemon:{Species:"cobblemon:'+s.lower()+'",PokemonOriginalTrainerType:"NONE",PokemonData:["uncatchable"]}}]'
            fn('birth/'+s.lower(),'execute if entity @e[type=cobblemon:pokemon,distance=..1.35] run return 0',
               spawn(s.lower(),3+2*j),f'tag {target} add or.{name}',f'tag {target} add or.'+f['behavior'],f'tag {target} add or.wild')
        if size==2:
            orders.append('execute positioned ~2 ~ ~ if block ~ ~ ~ air if block ~ ~1 ~ air run '+call('birth/'+choices[0].lower()))
        fn('pack/'+name,*orders)
    fn('fieldbook',menu('Fauna · Elige un ejemplar del hábitat.',button('Estudiar',2),button('Vínculo',3)),
       menu(button('Rastrear etapa II',94,'Junto al marcador de familia · nivel 4'),button('Rastrear etapa III',95,'Junto al marcador de familia · nivel 6')),
       say('Los rastreos atraen un ejemplar de prueba. No admite pacto. Vuelve al marcador original y estudia la familia base.','gray'),
       menu(button('Oficios',82),button('Taller',81),button('Guía',1)))
    fn('track',guard('score @s or.study matches 1..','Primero estudia la familia.'),
       guard('score @s or.track matches 0','Descansa entre rastreos.'),
       'scoreboard players operation @s or.count = @s or.study',
       test('temp',94,'scoreboard players add @s or.count 1'),test('temp',95,'scoreboard players add @s or.count 2'),
       save('n','count'),dynamic('track/go'))
    fn('track/go','$function origins:trail/$(n)')
    for f in FAMS:
        base=artists[f['id']]*10+1
        for j in (1,2):
            n=base+j
            if n not in SPEC:
                fn('trail/'+str(n),say('No existe esa etapa en esta familia.'))
                continue
            fam=f['id']
            mon=SPEC[n]['s'].lower()
            marker='@e[type=marker,tag=or.hab,distance=..15,limit=1,nbt={data:{family:"'+fam+'"}}]'
            fn('trail/'+str(n),guard(f'score @s or.lv matches {2*j+2}..',f'Necesitas nivel {2*j+2}.'),
               guard('entity '+marker,'Busca el hábitat original de '+fam.title()+'.'),
               'execute if entity @e[tag=or.elite,distance=..20] run return run '+say('Ya hay un ejemplar de prueba cerca.'),
               'execute at '+marker+' run function origins:elite/'+str(n))
            matcher='@e[type=cobblemon:pokemon,sort=nearest,distance=..1.5,limit=1,tag=!or.wild,tag=!or.champion,tag=!or.bound,nbt={Pokemon:{Species:"cobblemon:'+mon+'",PokemonData:["uncatchable"],PokemonOriginalTrainerType:"NONE"}}]'
            fn('elite/'+str(n),spawn(mon,6+j*2),f'tag {matcher} add or.elite',f'tag {matcher} add or.'+f['behavior'],
               f'execute if entity {matcher} run '+put('track',1200),f'tag {matcher} add or.wild',
               say('Rastro · '+SPEC[n]['s']+' · '+CAT[n]['name']))
    for n,d in SPEC.items():
        fn('drop/'+str(n),f'advancement revoke @s only origins:drop/{n}',
           guard('score @s or.lv matches 1..','Completa el rito.'),
           'execute store result score @s or.roll run random value 1..100',
           test('roll','..65',give(n)),test('roll','66..',say('No quedó un material especial.','gray')),
           'execute if items entity @s weapon.offhand shears[custom_data~{origins:{skin:1b}}] run function origins:skin/'+str(skin(n)),
           call('progress'))
    for k in (4020,4021,4022):
        fn('skin/'+str(k),'scoreboard players add @s or.skin 1',give(k),test('skin','10..',test('roll','..25',give(k))))
    functions['starter'].append('give @s shears[unbreakable={},custom_data={origins:{skin:1b}},custom_name=\'{"text":"Skinning","italic":false}\'] 1')
    functions['starter'].append('give @s wooden_sword[unbreakable={}] 1')
    for s in [f['id'] for f in FAMS]:
        for mon in families[s]['wild'].split(','):
            lines=functions['study/'+mon.lower()]
            i=next(i for i,a in enumerate(lines) if 'or.study ' in a)
            n=artists[s]*10+families[s]['stages'].split(',').index(mon)+1
            lines[i+1]=menu(mon+' · '+CAT[n]['name']+' · 65% ',button('Rastreo',83))
    functions['observe'][1]=functions['observe'][1].replace('tag=!or.bound','tag=!or.bound,tag=!or.elite')
    functions['observe'][0]=functions['observe'][0].replace('tag=!or.bound','tag=!or.bound,tag=!or.elite')

def write_advancements(pack):
    def on_kill(path,tag,kind=None):
        entity=dict(nbt=tag)
        if kind:entity['type']=kind
        if path.startswith('drop/') and 'fish/win/'+path.split('/')[1] in functions:
            alt='fish/win/'+path.split('/')[1]
            match=dict(condition='minecraft:entity_properties',entity='this',predicate=entity)
            hook=dict(condition='minecraft:entity_properties',entity='this',predicate=dict(nbt='{Tags:["or.angled"]}'))
            pack.writestr('data/origins/advancement/'+alt+'.json',json.dumps(dict(criteria=dict(win=dict(trigger='minecraft:player_killed_entity',conditions=dict(entity=[match,hook]))),rewards=dict(function='origins:'+alt))))
            entity=[match,dict(condition='minecraft:inverted',term=hook)]
        obj=dict(criteria=dict(win=dict(trigger='minecraft:player_killed_entity',conditions=dict(entity=entity))),rewards=dict(function='origins:'+path))
        pack.writestr('data/origins/advancement/'+path+'.json',json.dumps(obj))
    for n,d in SPEC.items():
        on_kill('drop/'+str(n),'{Tags:["or.wild"],Pokemon:{Species:"cobblemon:'+d['s'].lower()+'",PokemonOriginalTrainerType:"NONE",PokemonData:["uncatchable"]}}','cobblemon:pokemon')
    for j in range(9):on_kill('boss/win'+str(j),'{Tags:["or.champion'+str(j)+'"]}')

def integrate():
    keys='count high track potion boost slots skin fund wait'.split()+['j'+str(j) for j in range(8)]
    for j in range(4):keys.extend(['g'+str(j),'rank'+str(j),'dur'+str(j)])
    functions['load'].extend('scoreboard objectives add or.'+k+' dummy' for k in keys+['wins'])
    fn('starter',*(put(k,60 if k.startswith('dur') else 0) for k in keys+['wins']),'tag @s add or.six')
    harvest()
    recipebook()
    encounters()
    from settlement import settlement
    from wildlife import guardians,behavior
    guardians()
    settlement()
    behavior()
    functions['tick'].extend(['execute as @a[tag=!or.six,scores={or.lv=1..}] run function origins:starter',
      'execute as @e[type=interaction,tag=or.node] at @s run function origins:gather/tick',
      'execute as @e[type=marker,tag=or.hab] at @s run function origins:habitat/turn',
      'scoreboard players remove @a[scores={or.track=1..}] or.track 1',
      'scoreboard players remove @a[scores={or.potion=1..}] or.potion 1',
      'scoreboard players remove @e[tag=or.arena,scores={or.wait=1..}] or.wait 1',
      'execute if score #hud or.clock matches 0 as @a[tag=or.six] run function origins:accessories',
      'execute if score #hud or.clock matches 0 as @e[tag=or.champion] at @s run function origins:boss/keep'])
    for i,k in enumerate(['sage','desk','prof','fieldbook','challenge','tools','use','trade/sell','masters','access','recipes/0','recipes/1','recipes/2']):
        functions['menu'].append(test('temp',80+i,call(k)))
    functions['menu'].extend([test('temp','94..95',call('track')),test('temp',96,call('town')),
      *(test('temp',120+i,call('master/'+str(i))) for i in range(8)),
      test('temp','100..4299',save('num','temp')),test('temp','100..116',dynamic('tool/macro')),
      test('temp','1001..3999',dynamic('jdispatch')),test('temp','4100..4299',dynamic('craftjob'))])
    functions['guide'][0]=functions['guide'][0].replace('Cobre','Fichas')
    functions['guide'][3]=menu('Equipo ',*[button(k,61+i,'Nivel 2 · Consulta los componentes en el taller.') for i,k in enumerate(['Arma','Armadura','Talismán','Escudo'])])
    functions['guide'][4]=menu('Refinar ',*[button(k,65+i,'Sostén la pieza base y lleva los materiales de la etapa siguiente.') for i,k in enumerate(['Arma','Armadura','Talismán','Escudo'])])
    functions['guide'][5]=functions['guide'][5].replace('de cobre','fichas')
    functions['guide'][-1:]=[menu(button('Eira',80),button('Taller',81),button('Oficios',82),button('Rastreo',83),button('Desafiar',84)),menu(button('Accesorios',89),button('Consumir',86),button('Herramientas',85)),say('Golpea los nodos con la herramienta correcta. /trigger origins abre la guía.','gray')]
    functions['reset'][0]=functions['reset'][0].replace('de cobre','fichas')
    functions['damage'].insert(0,'scoreboard players operation @s or.hp += @s or.boost')
    functions['load'].append('scoreboard objectives add or.stars dummy')
    functions['accessories'].extend([put('stars',0),*(
        f'execute if items entity @s {pos} minecraft:echo_shard[custom_data~{{origins:{{kind:"{cat}",tier:{tier}}}}}] run scoreboard players add @s or.stars {tier-1}'
        for pos,cat in [('hotbar.6','ring'),('hotbar.7','ring'),('hotbar.8','pendant'),('inventory.0','relic')] for tier in [2,3]),
        test('stars','2..','scoreboard players add @s or.boost 1'),
        test('stars','4..','effect give @s regeneration 3 0 true'),
        test('stars','6..','scoreboard players add @s or.boost 1'),
        test('stars','8','effect give @s fire_resistance 3 0 true')])
    exchange()
    boss_patterns()

def boss_patterns():
    # Encounter-local telegraphs. Abandoned arenas reset without awarding a victory.
    functions['load'].extend(['scoreboard objectives add or.pulse dummy','scoreboard objectives add or.idle dummy'])
    functions['boss/keep'][0:0]=['execute if entity @a[distance=..28,gamemode=!spectator] run '+put('idle',0),
        'execute unless entity @a[distance=..28,gamemode=!spectator] run scoreboard players add @s or.idle 1',
        test('idle','120..','return run kill @s'),'scoreboard players add @s or.pulse 1']
    for i in range(9):
        r,j=divmod(i,3)
        scale=[4,5,7][j]
        pts=[]
        techniques=['Helada','Lumbre espectral','Alud','Coraza de hierro','Maleficio','Descarga','Salmuera','Aullido','Tormenta oscura']
        ailments=['slowness 3 1','weakness 4 0','slowness 2 3','mining_fatigue 3 0','darkness 3 0','slowness 2 2','hunger 5 1','weakness 5 0','blindness 2 0']
        pts.append('title @a[distance=..18,gamemode=adventure] actionbar '+json.dumps(dict(text=techniques[i]+' · ¡Sal del círculo!',color='gold'),ensure_ascii=False))
        for k in range(20):
            angle=math.pi*k/10
            pts.append(f'particle minecraft:{["snowflake","electric_spark","flame"][r]} ~{math.cos(angle)*scale:.2f} ~0.7 ~{math.sin(angle)*scale:.2f} 0 0.2 0 0.02 2')
        fn('warning/'+str(i),*pts)
        hit=f'@a[distance=..{scale},gamemode=adventure]'
        fn('pulse/'+str(i),put('pulse',0),
           f'effect give {hit} '+ailments[i]+' true',
           f'execute as {hit} run damage @s {j+2} minecraft:magic')
        functions[f'boss/keep{i}'].extend([test('pulse',f'{24-j*3}..{31-j*3}',call('warning/'+str(i))),
            test('pulse',str(32-j*3)+'..',call('pulse/'+str(i)))])
