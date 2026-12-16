"""Shared settlement, unlocked travel, local hunt contracts and guild work."""
from economy import *

PROJECTS=[
 ('Andamios',{4100:1,4110:1},'Blacksmithing y Carpentry'),
 ('Pabellón de descanso',{4120:1,4130:1},'Tailoring y Leatherworking'),
 ('Balizas del camino',{4140:1,4170:1},'Jewelry y Armorer'),
 ('Despensa comunitaria',{4150:1,4160:1},'Alchemy y Cooking')]
HUNT_LIST=[d for d in DATA if d['kind']=='site' and d['hunt']]
def settlement():
    functions['load']+=['scoreboard players add #commons or.fund 0']+['scoreboard objectives add or.'+k+' dummy' for k in ('hunt','bag','meal','hire','orders')]
    functions['starter'] += [put(k,0) for k in ('hunt','bag','meal','hire','orders')]
    functions['tick']+=['scoreboard players remove @a[scores={or.meal=1..}] or.meal 1','scoreboard players remove @a[scores={or.hire=1..}] or.hire 1']
    close=guard('entity @e[tag=or.sage,distance=..9]','Busca a Eira en la Ruina de las Tres Alas · 0 / 71 / −3.')
    hub=guard('entity @e[tag=or.hub,distance=..32]','Regresa al asentamiento.')
    for r,realm in enumerate(REALMS):
        for role in ('warrior','mage','priest','hunter','rogue'):
            dest=functions['rite/'+realm.lower()+'/'+role]
            dest[-2:-1]=['spawnpoint @s 0 71 0',call('starter'),say(f'{realm} · Tu hogar está en la ruina central.'),call('sage')]
        lines=[say('Eira · '+realm),say('Las alas indican los reinos. Busca las mesas al sur (0, 71, 21).'),
               menu(button('Primeros pasos',117),button('Reconstruir',130),button('Viajes',132),button('Caza',131)),
               say('Busca los dos resonadores de cada mazmorra y despierta a su alfa en el círculo.','aqua')]
        for j,key in enumerate(BOSSES):
            bx,by,bz=here(r,'mine' if j==0 else key)
            lines.append(say(f'Nv. {LEVELS[j]} · {PLACES[key][1][r]} · {bx} / {by+1} / {bz} · '+BOSS_NAMES[r][j],'gray'))
        for k in ('hollow','altar'):
            a,h,b=here(r,k)
            lines.append(say(f'{PLACES[k][1][r]} · {a} / {h+1} / {b}','aqua'))
        fn('sage/'+str(r),*lines,menu('Victorias ',score('wins'),button('Guía',1)))
    fn('sage',close,*(test('realm',r+1,call('sage/'+str(r))) for r in range(3)))
    commons=dict(score=dict(name='#commons',objective='or.fund'))
    board=[close,menu('Ruina común · ',commons,' / 12 aportes'),say('Tres entregas por obra. Cada aporte requiere ambos productos y paga 4 fichas.')]
    donate=[close]
    for j,(name,cost,jobs) in enumerate(PROJECTS):
        cond=f'execute if score #commons or.fund matches {3*j}..{3*j+2} run '
        board.extend([cond+say(name+' · '+jobs,'aqua'),cond+say(describe(cost))])
        donate.append(cond+'return run '+call('town/pay'+str(j)))
        fn('town/pay'+str(j),*ask(cost),*take(cost),'scoreboard players add #commons or.fund 1','scoreboard players add @s or.ore 4',
           f'execute if score #commons or.fund matches {3*j+3} run function origins:town/stage{j}',call('board'))
        build=['tellraw @a '+json.dumps(dict(text='Tres Alas · '+name+' completado',color='gold'),ensure_ascii=False)]
        for a in (-9,9):
            for b in (-9,9):
                build.append([f'fill {a} 71 {b} {a} 77 {b} quartz_pillar',
                    f'fill {a-3} 78 {b-3} {a+3} 78 {b+3} cyan_wool',
                    f'setblock {a} 79 {b} sea_lantern',
                    f'setblock {a} 71 {b+2} hay_block'][j])
        fn('town/stage'+str(j),*build)
    fn('board',*board,'execute if score #commons or.fund matches 12.. run '+say('Despensa abierta. Una ración cada diez minutos.'),
       menu(button('Entregar lote',96),button('Ración',134),button('Sabia',80)))
    fn('town',*donate,say('Ya completamos todas las obras.'))
    fn('meal',hub,guard('score #commons or.fund matches 12..','Primero completa la despensa.'),
       guard('score @s or.meal matches 0','La siguiente ración tarda diez minutos.'),put('meal',12000),'give @s bread 3')
    fn('travel/home',guard('entity @e[tag=or.post,distance=..9]','Busca un puesto de viaje.'),'tp @s 0.5 71 0.5')
    travel=[menu('Rutas · ',score('ore'),' fichas ',button('Regresar desde el puesto',133)),say('Descubre el puesto a pie. El regreso es gratuito. Ida a tu reino por 4 fichas.')]
    for j in range(6):
        k=['camp','ford'][j%2]
        r=j//2
        name=PLACES[k][1][r]
        x,y,z=here(r,k)
        functions['tick'].append(f'execute if score #hud or.clock matches 0 as @a[tag=or.six,tag=!or.seen{j}] at @s if entity @e[tag=or.post{j},distance=..9] run function origins:visit/{j}')
        fn('visit/'+str(j),f'tag @s add or.seen{j}',menu(name+' descubierto.',button('Viajes',132)))
        fn('travel/'+str(j),hub,guard(f'score @s or.realm matches {r+1}','Solo puedes viajar a tu propio reino.'),guard(f'entity @s[tag=or.seen{j}]','Visita este puesto a pie primero.'),
            guard('score @s or.ore matches 4..','Necesitas cuatro fichas.'),f'tp @s {x+.5} {y+1} {z+2.5}','scoreboard players remove @s or.ore 4')
        travel+= [f'execute if score @s or.realm matches {r+1} if entity @s[tag=or.seen{j}] run '+menu(button(name,150+j),f'{x} / {z}'),
                  f'execute if score @s or.realm matches {r+1} unless entity @s[tag=or.seen{j}] run '+say(name+f' · {x} / {z} · sin descubrir','gray')]
        functions['menu'].append(test('temp',150+j,call('travel/'+str(j))))
    fn('travel',*travel)
    for n,path in [(130,'board'),(131,'hunt'),(132,'travel'),(133,'travel/home'),(134,'meal'),(135,'hunt/cancel'),(136,'guild')]:
        functions['menu'].append(test('temp',n,call(path)))
    functions['guide'].append(menu(button('Asentamiento',130),button('Caza',131),button('Viajes',132),button('Pedidos de taller',136)))
    functions['desk'].append(menu(button('Pedidos de artesanos',136)))
    contracts()
    guild()

def contracts():
    fn('hunt/cancel',put('hunt',0),put('bag',0),say('Encargo de caza cancelado.'))
    fn('hunt/reward',put('hunt',0),put('bag',0),put('hire',1200),'scoreboard players add @s or.ore 9',
        say('Caza completada · +9 fichas. Descansa un minuto.'))
    fn('hunt/count','scoreboard players add @s or.bag 1',menu('Caza · ',score('bag'),' / 3'),test('bag','3..',call('hunt/reward')))
    actions=[]
    for i,d in enumerate(HUNT_LIST,1):
        a,h,b=d['pos']
        name=d['hunt']
        goal=d['name']+' · '+name.title()+f' · {a} / {h+1} / {b}'
        actions.append(test('hunt',i,'return run '+menu(goal+' · ',score('bag'),' / 3',button('Cancelar',135))))
        fn('hunt/start'+str(i),put('hunt',i),put('bag',0),say(goal+' · Consigue tres bajas de esta familia en el coto.'))
        for n,s in SPEC.items():
            if s['family']==name:
                functions['drop/'+str(n)].append(f'execute if score @s or.hunt matches {i} if entity @s[x={a},y={h+1},z={b},distance=..33] run function origins:hunt/count')
    actions.append(guard('score @s or.hire matches 0','Espera un minuto entre contratos.'))
    for i,d in enumerate(HUNT_LIST,1):
        a,h,b=d['pos']
        actions.append(f'execute if entity @s[x={a},y={h+1},z={b},distance=..30] run return run function origins:hunt/start{i}')
    for r in range(3):
        fn('hunt/list'+str(r),say('Acércate a un coto y pulsa Caza. Cada contrato paga 9 fichas.'),
            *(say(f"{d['name']} · {d['hunt'].title()} · {d['pos'][0]} / {d['pos'][2]}",'aqua') for d in HUNT_LIST if d['r']==r))
    fn('hunt',*actions,*(test('realm',r+1,call('hunt/list'+str(r))) for r in range(3)))

def guild():
    # A repeating circuit of workshop requests. Products may be supplied by other players.
    lines=[SHOP,say('Suministros de expedición · Entrega en orden. Al terminar vuelve a empezar.')]
    for j,job in enumerate(JOBS):
        k=4100+10*j
        act='guild/pay'+str(j)
        cost={k:2}
        lines.append(test('orders',j,menu(job+' · '+describe(cost),button('Entregar por 8 fichas',160+j))))
        fn(act,SHOP,guard(f'score @s or.orders matches {j}','Consulta el pedido actual.'),*ask(cost),*take(cost),
           'scoreboard players add @s or.ore 8',put('orders',(j+1)%8),call('guild'))
        functions['menu'].append(test('temp',160+j,call(act)))
    fn('guild',*lines)
