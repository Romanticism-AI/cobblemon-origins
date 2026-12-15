"""Player allocation and specialisations. All grants are computed on the server."""
from economy import *
STATS=['Potencia','Temple','Agilidad','Espíritu']
HELP=['+1 daño de habilidad','+2 de salud máxima','−0,5 s de espera en técnicas de clase','+1 de vínculo por avance y −1 s en especial']
MASTERY=['Impacto · +2 de daño con 50% de vínculo y equipo compatible',
         'Presencia · +2 de salud y absorción 4 s al lanzar la especial',
         'Cadencia · las técnicas de clase se recargan 1 s antes',
         'Persistencia · la especial regenera al grupo durante 6 s']
def allocate():
    keys=['stat1','stat2','stat3','stat4','mastery','free','cdcut']
    functions['load'].extend('scoreboard objectives add or.'+k+' dummy' for k in keys)
    functions['starter'].extend(put(k,0) for k in keys)
    functions['menu']+= [test('temp',190,call('build/view')),test('temp',199,call('build/refund'))]
    functions['guide'].append(menu(button('Atributos',190),button('Técnicas',5),button('Remolinos',185)))
    functions['tree'].append(menu(button('Atributos y maestría',190),' · 25% senda · 50% segundo rasgo · 62% combinación · 94% resonancia · 100% plenitud'))
    fn('build/free','scoreboard players operation @s or.free = @s or.lv','scoreboard players remove @s or.free 1',
       *(f'scoreboard players operation @s or.free -= @s or.stat{i}' for i in range(1,5)))
    view=[call('build/free'),menu('Nv. ',score('lv'),'   Puntos disponibles ',score('free'),'   Maestría ',score('mastery')),
          say('Un punto por nivel desde el 2. Con tres rangos y nivel 7 eliges una sola maestría.','gray')]
    for i,(stat,helptext,m) in enumerate(zip(STATS,HELP,MASTERY),1):
        key='stat'+str(i)
        view+=[menu(button('+ '+stat,190+i,helptext),score(key),'/3  ',helptext),
               menu(button(str(i)+' · '+m,194+i,'Elegir maestría de '+stat))]
        fn('build/point'+str(i),call('build/free'),guard('score @s or.free matches 1..','Sin puntos disponibles.'),
            guard('score @s or.'+key+' matches ..2','Este atributo ya tiene tres rangos.'),
            'scoreboard players add @s or.'+key+' 1',call('build/health') if i==2 else '',call('build/view'))
        fn('build/master'+str(i),guard('score @s or.lv matches 7..','Requiere nivel 7.'),
           guard('score @s or.'+key+' matches 3','Sube este atributo al rango 3.'),
           guard('score @s or.mastery matches 0','Ya elegiste una maestría.'),put('mastery',i),
           call('build/health') if i==2 else '',say(m,'aqua'))
        functions['menu'].extend([test('temp',190+i,call('build/point'+str(i))),test('temp',194+i,call('build/master'+str(i)))])
    fn('build/view',*view,menu(button('Restablecer atributos y maestría · 6 fichas en el taller',199),button('Árbol',5)))
    health='attribute @s minecraft:generic.max_health modifier '
    fn('build/health',health+'remove origins:temple',health+'remove origins:presence',
       *(test('stat2',j,health+'add origins:temple '+str(2*j)+' add_value') for j in (1,2,3)),
       test('mastery',2,health+'add origins:presence 2 add_value'))
    # Restore permanent modifiers on respawn. Reapplying them each tick would clip health.
    functions['load'].append('scoreboard objectives add or.deaths deathCount')
    functions['tick'].append('execute as @a[tag=or.six,scores={or.deaths=1..}] unless entity @s[nbt={Health:0.0f}] run function origins:build/respawn')
    fn('build/respawn',call('build/health'),put('deaths',0))
    fn('build/refund',SHOP,call('build/free'),'execute store result score @s or.count run scoreboard players get @s or.lv',
       'scoreboard players remove @s or.count 1',guard('score @s or.free < @s or.count','No tienes puntos asignados.'),
       guard('score @s or.ore matches 6..','Necesitas 6 fichas.'),'scoreboard players remove @s or.ore 6',
       *(put(k,0) for k in keys),call('build/health'),call('build/view'))
    functions['damage'][:0]=['scoreboard players operation @s or.hp += @s or.stat1',
       test('mastery',1,test('ready',1,test('bond','50..','scoreboard players add @s or.hp 2')))]
    functions['progress'].insert(-1,test('mate','1..','scoreboard players operation @s or.bond += @s or.stat4'))
    functions['branch'].insert(0,guard('score @s or.mate matches 1..','Necesitas un pacto activo.'))
    # Successful casts only. An interrupted or rejected action cannot change an existing timer.
    for i in range(1,6):
        timer='cd'+str(i)
        fn('build/cd'+str(i),*(test('stat4' if i==5 else 'stat3',v,'scoreboard players remove @s or.'+timer+' '+str(v*(20 if i==5 else 10))) for v in range(1,4)),
           test('mastery',3,'scoreboard players remove @s or.'+timer+' 20') if i!=5 else '',
           test(timer,'..19',put(timer,20)))
    for r in rows('roles'):
        functions['skill/'+r['key']].append(call('build/cd'+r['slot']))
    # Only successful jobs reach this bonus. Character and trade progress remain separate.
    for code,rec in RECIPES.items():
        j=JOBS.index(rec['job'])
        tag='or.made'+str(code)
        lines=functions['job/'+str(code)]
        lines[-1:-1]=['execute unless entity @s[tag='+tag+'] run scoreboard players add @s or.j'+str(j)+' 1',
          'execute unless entity @s[tag='+tag+'] run '+say('Receta aprendida · +1 práctica adicional.','green'),
          'tag @s add '+tag]
    functions['prof'].append(say('La primera elaboración de cada receta de taller da dos prácticas. Repetirla da una.','gray'))
