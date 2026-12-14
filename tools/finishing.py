"""Optional timing windows for gathering and quality-limited item finishing."""
from economy import *

def modifiers(pack):
    for q in (2,3):
        tag='{"origins_finish":'+str(q)+'}'
        line=dict(text='Acabado Q'+str(q)+' · '+['Fino','Excepcional'][q-2],italic=False,color=['aqua','gold'][q-2])
        pack.writestr('data/origins/item_modifier/finish'+str(q)+'.json',json.dumps([
            dict(function='minecraft:set_custom_data',tag=tag),
            dict(function='minecraft:set_lore',lore=[line],mode='replace_all')]))
    pack.writestr('data/origins/item_modifier/spend.json',json.dumps(dict(function='minecraft:set_count',count=-2,add=True)))

def quality():
    keys='precision chain window note sample start grade blank usable edge defense'.split()
    functions['load']+=['scoreboard objectives add or.'+k+' dummy' for k in keys]
    functions['starter']+=[put(k,0) for k in keys]
    # Hits within this window only improve yield, never gate the first harvest.
    node='@e[type=interaction,tag=or.current,limit=1,distance=..5]'
    for i in range(len(NODES)):
        strike=functions['gather/strike'+str(i)]
        line=next(j for j,a in enumerate(strike) if ' or.id = @s or.id' in a and 'operation' in a)
        strike[line:line]=[put('precision',0),f'execute if score {node} or.lock matches 38..48 run '+put('precision',1),
            test('precision',1,'playsound minecraft:block.amethyst_block.hit player @s ~ ~ ~ 0.55 1.5')]
        pay=functions['gather/pay'+str(i)]
        ix=next(j for j,a in enumerate(pay) if 'or.roll matches ..64' in a)
        pay[ix:ix]=[test('precision',1,'scoreboard players add @s or.roll 12'),test('precision',1,say('Extracción precisa · +12 a la tirada','aqua'))]
    functions['gather/tick'].append('execute if score @s or.lock matches 48 run particle minecraft:happy_villager ~ ~1.25 ~ .2 .12 .2 0 6')
    functions['tick'].append('scoreboard players remove @a[scores={or.window=1..}] or.window 1')
    functions['desk'].append(menu(button('Analizar',170),button('Acabado',171),button('Cómo jugar',175)))
    functions['prof'].append(menu(button('Analizar',170),button('Técnicas de taller',175)))
    functions['menu'].extend([test('temp',170,call('fine/read')),test('temp',171,call('fine/start')),
        test('temp','172..174',call('fine/play')),test('temp',175,call('fine/help'))])
    fn('fine/help',say('Extrae al ver las partículas verdes. Un último golpe preciso mejora el rendimiento.'),
       say('Taller · Pieza en la mano principal y dos recursos extraídos Q2 o Q3 en la secundaria. El grado debe alcanzar la etapa de la pieza.'),
       say('Responde a tres señales. Si fallas o el tiempo se agota, conservas los materiales. El refinado de etapa sustituye el acabado.'),
       menu(button('Analizar',170),button('Comenzar',171)))
    fn('fine/read',guard('items entity @s weapon.offhand minecraft:echo_shard[custom_data~{origins:{kind:"node"}}]','Sostén un recurso de nodo en la mano secundaria.'),
       'execute store result score @s or.grade run data get entity @s Inventory[{Slot:-106b}].components."minecraft:custom_data".origins.grade',
       'execute store result score @s or.sample run data get entity @s Inventory[{Slot:-106b}].components."minecraft:custom_data".origins.tier',
       menu('Análisis · Grado ',score('sample'),' / Pureza Q',score('grade')),
       test('grade',1,say('Material de producción. Se usa en las recetas ordinarias.')),
       test('grade',2,say('Fino · +1 al daño de habilidades en mano o 1 punto de protección equipada.')),
       test('grade',3,say('Excepcional · +2 al daño de habilidades en mano o 2 puntos de protección equipada.')))
    fn('fine/validate',put('usable',0),SHOP,
       guard('items entity @s weapon.mainhand *[custom_data~{origins:{gear:1b}}]','Sostén un arma, armadura, talismán o escudo de ORIGINS.'),
       guard('items entity @s weapon.offhand minecraft:echo_shard[custom_data~{origins:{kind:"node"}},count~{min:2}]','Necesitas una pila de dos o más recursos en la mano secundaria.'),
       'execute store result score @s or.blank run data get entity @s SelectedItem.components."minecraft:custom_data".origins.species',
       'scoreboard players operation @s or.blank %= #ten or.temp',
       call('fine/read'),guard('score @s or.sample >= @s or.blank','Necesitas materia prima de grado igual o superior a la etapa.'),
       guard('score @s or.grade matches 2..3','Usa pureza Q2 o Q3.'),put('edge',0),
       'execute if items entity @s weapon.mainhand *[custom_data~{origins_finish:2}] run '+put('edge',2),
       'execute if items entity @s weapon.mainhand *[custom_data~{origins_finish:3}] run '+put('edge',3),
       guard('score @s or.grade > @s or.edge','El acabado actual es igual o superior.'),put('usable',1))
    fn('fine/start',put('window',0),call('fine/validate'),test('usable',0,'return 0'),
       'execute store result score @s or.start run data get entity @s SelectedItem.components."minecraft:custom_model_data"',
       'scoreboard players operation @s or.sample = @s or.grade',put('chain',0),call('fine/signal'))
    fn('fine/signal',put('window',140),'execute store result score @s or.note run random value 172..174',
       *(test('note',i,menu('Señal · '+label+'   ',button('Sol',172),button('Luna',173),button('Estrella',174))) for i,label in enumerate(['Sol','Luna','Estrella'],172)))
    fn('fine/play',SHOP,guard('score @s or.window matches 1..','La señal terminó. Inicia una prueba en el taller.'),put('window',0),
       guard('score @s or.temp = @s or.note','Señal incorrecta. Conservas los materiales.'),
       'scoreboard players add @s or.chain 1',test('chain','..2','return run '+call('fine/signal')),
       'scoreboard players operation @s or.note = @s or.sample',call('fine/validate'),test('usable',0,'return 0'),
       'execute store result score @s or.blank run data get entity @s SelectedItem.components."minecraft:custom_model_data"',
       guard('score @s or.blank = @s or.start','La pieza cambió.'),
       guard('score @s or.grade = @s or.note','Cambió la pureza de la muestra.'),put('usable',0),
       *(test('grade',i,f'execute store success score @s or.usable run item modify entity @s weapon.mainhand origins:finish{i}') for i in (2,3)),
       guard('score @s or.usable matches 1','No se pudo aplicar el acabado.'),
       'item modify entity @s weapon.offhand origins:spend',say('Acabado aplicado. La pieza conserva su identidad.','aqua'))
    functions['accessories'] += [put('defense',0)]
    for slot in ['weapon.mainhand','weapon.offhand','armor.chest','armor.feet']:
        for q in (2,3):
            check=f'execute if items entity @s {slot} *[custom_data~{{origins_finish:{q}}}] run '
            key='boost' if slot=='weapon.mainhand' else 'defense'
            functions['accessories'].append(check+f'scoreboard players add @s or.{key} '+str(q-1))
    functions['accessories']+=[test('defense','2..','effect give @s resistance 2 0 true'),
                                test('defense','4..','effect give @s regeneration 2 0 true')]
