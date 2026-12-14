"""ORIGINS workshop, harvests, field encounters, and trusted trigger routing."""
from server import fn,say,menu,score,put,test,guard,call,save,dynamic,button,functions,realms
from trades import *
from lands import *
import json
SHOP=guard('entity @e[type=marker,tag=or.shop,distance=..9]','Necesitas un taller. Sigue el camino o visita el mercado.')
def give(k,q=1):
    return f'give @s {item(k)} {q}'
def ask(cost):
    result=[]
    for k,num in cost.items():
        result.extend([f'execute store result score @s or.count run clear @s {match(k)} 0',
            guard(f'score @s or.count matches {num}..',f"Necesitas {num} × {CAT[k]['name']}.")])
    return result
def take(cost):
    return [f'clear @s {match(k)} {num}' for k,num in cost.items()]
def charge(commands,cost):
    # All inventory and slot checks precede the mutation. The server executes this in one function.
    ix=next(i for i,c in enumerate(commands) if 'store success score @s or.ready' in c)
    return [SHOP,*commands[:ix],*ask(cost),*commands[ix:ix+2],*take(cost),*commands[ix+2:]]
def recipebook():
    for g in GEAR:
        if g['cat'] in ('ring','pendant','relic'):continue
        code=61+['weapon','armor','charm','shield'].index(g['cat'])
        name=f"make/{g['n']}/{code}"
        functions[name]=charge(functions[name],g['cost'])
    intro=[SHOP,menu('Taller · ',score('ore'),' fichas  ',button('Herramientas',85),button('Oficios',82),button('Vender',87,'Vende una unidad del drop especial que sostienes.')),
         menu('Recetas ',*[button(k,90+i) for i,k in enumerate(['I','II','III'])],button('Accesorios',89),button('Equipo',1)),
         menu(button('Usar consumible',86),button('Artesanía',88),button('Guía de campo',83))]
    fn('desk',*intro)
    for t in range(3):
        options=[SHOP,say(['Aprendiz','Oficial','Maestría'][t]+' · Pasa el cursor para consultar ingredientes.')]
        for j in range(0,12,2):
            btn=[]
            for a in (j,j+1):
                code=list(RECIPES)[12*t+a]
                rec=RECIPES[code]
                btn.append(button(CAT[code]['name'],code,rec['job']+' · '+describe(rec['inputs'])))
            options.append(menu(*btn))
        fn('recipes/'+str(t),*options,menu(button('Volver',81)))
    fn('craftjob','$function origins:job/$(num)')
    for code,rec in RECIPES.items():
        j=JOBS.index(rec['job'])
        tier=rec['tier']
        inputs=rec['inputs']
        checks=[SHOP]
        if tier>=2:checks.append(guard(f'score @s or.j{j} matches {3 if tier==2 else 9}..','Practica este oficio con recetas de menor grado.'))
        if tier==3:checks.append(guard(f'entity @s[tag=or.master{j}]','Requiere especialización. Puedes intercambiar los componentes.'))
        checks.extend(ask(inputs))
        # All-grade batches can produce one extra component. Only the grade of the actual stack counts.
        first=next(iter(inputs))
        checks.extend([put('fine',0),f'execute store result score @s or.count run clear @s {match(first)} 0'])
        if 4000<=first<4012:
            checks.extend([f'execute store result score @s or.high run clear @s minecraft:echo_shard[custom_data~{{origins:{{mat:{first},grade:3}}}}] 0',
              'execute if score @s or.count = @s or.high run '+put('fine',1)])
        fn('job/'+str(code),*checks,*take(inputs),give(code),test('fine',1,give(code)),
           f'scoreboard players add @s or.j{j} 1',menu(rec['job']+' · ',score('j'+str(j)),' prácticas · '+CAT[code]['name'],button('Taller',81)))
    masters=[say('Especializaciones · dos plazas por personaje. Nueve prácticas para elegir.')]
    for j,job in enumerate(JOBS):
        masters.append(menu(button(job,120+j),score('j'+str(j)), ' prácticas'))
        fn('master/'+str(j),SHOP,guard(f'score @s or.j{j} matches 9..','Necesitas nueve prácticas.'),
           guard(f'entity @s[tag=!or.master{j}]','Especialidad ya elegida.'),guard('score @s or.slots matches ..1','Ya tienes dos especialidades.'),
           f'tag @s add or.master{j}','scoreboard players add @s or.slots 1',say('Especialidad elegida · '+job))
    fn('masters',*masters)
    fn('trade/sell',SHOP,guard('items entity @s weapon.mainhand minecraft:echo_shard[custom_data~{origins:{kind:"drop"}}]','Sostén un drop especial.'),
       'execute store result score @s or.count run data get entity @s SelectedItem.components."minecraft:custom_data".origins.tier',
       'execute store result score @s or.ready run data get entity @s SelectedItem.components."minecraft:custom_data".origins.mat',save('n','ready'),dynamic('trade/dispatch'))
    fn('trade/dispatch','$function origins:sell/$(n)')
    for n,d in SPEC.items():
        price=[3,7,15][d['stage']-1]
        fn('sell/'+str(n),*take({n:1}),f'scoreboard players add @s or.ore {price}',say('Venta · +'+str(price)+' fichas'))
    fn('access',SHOP,guard('score @s or.study matches 1..','Estudia una familia primero.'),save('id','study'),dynamic('jmenu'))
    fn('jmenu','$function origins:jewels/$(id)')
    for f in FAMS:
        base=int(ART[f['id']]['series'])*10+1
        lines=[say('Equipa anillos en 7 y 8, colgante en 9 y reliquia en la primera casilla de la mochila.')]
        for t,s in enumerate(f['stages'].split(',')):
            n=base+t
            btn=[]
            for j,cat in enumerate(('ring','pendant','relic'),1):
                code=n+1000*j
                amount=kit(n,cat,cat)
                if t:amount[code-1]=1
                btn.append(button(['Anillo','Colgante','Reliquia'][j-1],code,describe(amount)))
                fn('jewel/'+str(code),SHOP,guard(f'score @s or.study matches {base}','Estudia esta familia.'),
                  guard(f'score @s or.lv matches {2*t+2}..',f'Necesitas nivel {2*t+2}.'),*ask(amount),*take(amount),give(code),say(CAT[code]['name']))
            lines.append(menu(s,*btn))
        fn('jewels/'+str(base),*lines)
    fn('jdispatch','$function origins:jewel/$(num)')
    fn('accessories',put('boost',0),
       *('execute if items entity @s hotbar.'+str(i)+' minecraft:echo_shard[custom_data~{origins:{kind:"ring"}}] run scoreboard players add @s or.boost 1' for i in (6,7)),
       'execute if items entity @s hotbar.8 minecraft:echo_shard[custom_data~{origins:{kind:"pendant"}}] run effect give @s speed 3 0 true',
       'execute if items entity @s inventory.0 minecraft:echo_shard[custom_data~{origins:{kind:"relic"}}] run effect give @s resistance 3 0 true')
    fn('use',guard('score @s or.potion matches 0','Espera antes de consumir otra unidad.'),
       *(f'execute if items entity @s weapon.mainhand {match(k)} run return run function origins:use/{k}' for k in RECIPES if k//10 in (416,420,421,422,423)),
       say('Sostén un caldo, venda, elixir, pulimento o esencia.'))
    for k in RECIPES:
        t=k%10
        effects={416:[f'effect give @s saturation 1 {t+1} true',f'effect give @s regeneration {4+t*3} 0 true'],
            420:[f'effect give @s instant_health 1 {t} true'],421:[f'effect give @s water_breathing {60*(t+1)} 0 true',f'effect give @s dolphins_grace {20*(t+1)} 0 true'],
            422:[f'effect give @s strength {15*(t+1)} 0 true'],423:[f'effect give @s absorption {25*(t+1)} {t} true']}
        if k//10 in effects:fn('use/'+str(k),*take({k:1}),*effects[k//10],put('potion',300))

def harvest():
    # Unbreakable bases have a server-side wear counter per trade. Tools can be repaired without being destroyed.
    names=['Pico','Hacha','Hoz','Caña']
    node='@e[type=interaction,tag=or.current,limit=1,distance=..5]'
    fn('gather/tick',test('respawn','1..','scoreboard players remove @s or.respawn 1'),
       test('respawn',0,call('gather/restore')),test('lock','1..','scoreboard players remove @s or.lock 1'),
       test('lock',0,put('hits',0)),'execute if data entity @s attack run function origins:gather/hit')
    fn('gather/restore','scoreboard players reset @s or.respawn',*(f'execute if entity @s[tag=or.n{i}] if block ~ ~ ~ {v[4]} run setblock ~ ~ ~ {v[3]}' for i,v in enumerate(NODES)))
    fn('gather/hit','tag @s add or.current',
       *(f'execute if entity @s[tag=or.n{i}] if block ~ ~ ~ {v[3]} on attacker if entity @s[type=player,gamemode=!spectator,distance=..4.5,scores={{or.lv=1..,or.swing=0}}] run function origins:gather/strike{i}' for i,v in enumerate(NODES)),
       'tag @s remove or.current','data remove entity @s attack')
    toolmenu=[say('Cada kit empieza con 60 usos. Repara en el taller con 2 de cobre.')]
    prof=[say('Experiencia de recolección · Grado II a 6 extracciones y III a 16.')]
    for j,label in enumerate(names):
        prof.append(menu(NODES[j*3][1]+' · ',score('g'+str(j)),'   Grado ',score('rank'+str(j)),'   Usos ',score('dur'+str(j))))
        toolmenu.append(menu(button(label+' I',100+j,'Recupera una herramienta básica.'),button('II',104+j,'6 extracciones · 1 Lingote I y 1 Listón I'),button('III',108+j,'16 extracciones · 2 Lingotes II y 1 Listón II'),button('Reparar',112+j)))
        for tier in range(3):
            mat=NODES[3*j][2].split()[tier]
            tool=mat+'[unbreakable={},custom_data={origins:{tool:'+str(j)+',rank:'+str(tier+1)+'}},custom_name=\'{"text":"'+label+' '+['I','II','III'][tier]+'","italic":false}\']'
            cost={} if tier==0 else {4100+tier-1:tier,4110+tier-1:1}
            checks=[SHOP,guard(f'score @s or.g{j} matches {[0,6,16][tier]}..','Falta experiencia de recolección.')]
            if tier==0:checks.append(guard('score @s or.lv matches 1..','Completa el rito.'))
            if not tier:checks.extend([f'execute store result score @s or.count run clear @s {mat}[custom_data~{{origins:{{tool:{j},rank:1}}}}] 0',guard('score @s or.count matches 0','Ya llevas esta herramienta.')])
            fn('tool/'+str(100+tier*4+j),*checks,*ask(cost),*take(cost),f'give @s {tool} 1')
            if tier==0:functions['starter'].append('give @s '+tool+' 1')
        fn('tool/'+str(112+j),SHOP,guard(f'score @s or.dur{j} matches ..59','Sin desgaste.'),*ask({4000:2}),*take({4000:2}),put('dur'+str(j),60),say('Herramienta reparada.'))
    fn('tools',*toolmenu,menu(button('Repuesto de emergencia',116,'Si la minería está agotada, recupera 5 usos para extraer cobre.')))
    fn('tool/116',SHOP,guard('score @s or.dur0 matches 0','Todavía puedes extraer cobre.'),put('dur0',5))
    fn('prof',*prof,menu('Skinning · ',score('skin'),'  ',button('Especialidades',88)))
    fn('tool/macro','$function origins:tool/$(num)')
    for i,(name,job,tools,on,off,secs) in enumerate(NODES):
        j,t=divmod(i,3)
        rank='rank'+str(j)
        fn('gather/strike'+str(i),put('swing',8),put(rank,0),
           *(f'execute if items entity @s weapon.mainhand {tool}[custom_data~{{origins:{{tool:{j},rank:{a+1}}}}}] run '+put(rank,a+1) for a,tool in enumerate(tools.split())),
           guard(f'score @s or.{rank} matches {t+1}..',f'Necesitas {names[j]} de grado {t+1} o superior.'),
           guard(f'score @s or.g{j} matches {[0,6,16][t]}..',job+' · experiencia insuficiente.'),
           guard(f'score @s or.dur{j} matches 1..','Herramienta gastada. Visita el taller.'),
           f'execute if score {node} or.lock matches 1.. unless score {node} or.id = @s or.id run return run '+say('Otro jugador está extrayendo aquí.','red'),
           f'scoreboard players operation {node} or.id = @s or.id',f'scoreboard players set {node} or.lock 60',
           f'scoreboard players add {node} or.hits 1',test(rank,f'{t+2}..',f'scoreboard players add {node} or.hits 1'),
           'particle minecraft:crit ~ ~1 ~ 0.2 0.2 0.2 0.1 6',
           f'execute if score {node} or.hits matches 1 run '+say(name+' · ◆◇◇','yellow'),
           f'execute if score {node} or.hits matches 2 run '+say(name+' · ◆◆◇','yellow'),
           f'execute if score {node} or.hits matches 3.. run function origins:gather/pay{i}')
        fn('gather/drain'+str(i),f'setblock ~ ~ ~ {off}',put('lock',0),put('hits',0),put('respawn',secs*20))
        def grade(n):
            return item(4000+i).replace('mat:',f'grade:{n},mat:').replace('"'+name+'"','"'+name+' · Q'+str(n)+'"')
        fn('gather/pay'+str(i),f'execute as {node} at @s run function origins:gather/drain{i}',
           f'scoreboard players add @s or.g{j} 1',f'scoreboard players remove @s or.dur{j} 1',
           'execute store result score @s or.roll run random value 1..100',test(rank,'2..','scoreboard players add @s or.roll 5'),
           test('g'+str(j),'16..','scoreboard players add @s or.roll 7'),
           test('roll','..64','give @s '+grade(1)+' 2'),test('roll','65..90','give @s '+grade(2)+' 3'),
           test('roll','91..','give @s '+grade(3)+' 4'),test('roll','83..',give(4023+j)),
           call('progress'),menu(name+' · ◆◆◆  ',job+' ',score('g'+str(j)),button('Oficios',82)))

def exchange():
    """Produce a chat recipe card per progression stage and a backstop for absent artisans."""
    for f in FAMS:
        base=ART[f['id']]['series']
        first=int(base)*10+1
        lines=[say(f['stages'].split(',')[0]+' · Pasa el cursor para ver materiales.')]
        for i,s in enumerate(f['stages'].split(',')):
            btn=[]
            for g in GEAR:
                if g['n']!=first+i or g['cat'] not in ['weapon','armor','charm','shield']:continue
                cat=['weapon','armor','charm','shield'].index(g['cat'])
                hint=g['name']+' · '+describe(g['cost'])+(' + pieza anterior en la mano' if i else '')
                btn.append(button(['Arma','Armadura','Talismán','Escudo'][cat],61+cat+(4 if i else 0),hint))
            lines.append(menu(s+' · Nv. '+str(2*i+2),*btn))
        fn('card/'+str(first),*lines,menu(button('Accesorios',89),button('Componentes',81)))
    fn('cards',guard('score @s or.study matches 1..','Estudia una familia primero.'),save('id','study'),dynamic('card/go'))
    fn('card/go','$function origins:card/$(id)')
    market=[SHOP,say('Encargos de maestría · Aporta los ingredientes y paga 18 fichas. El artesano conserva la experiencia.')]
    for j,job in enumerate(JOBS):
        k=4102+j*10
        ins=RECIPES[k]['inputs']
        market.append(menu(button(CAT[k]['name'],140+j,describe(ins)+' + 18 fichas'),job))
        fn('order/'+str(j),SHOP,guard('score @s or.lv matches 6..','Requiere nivel 6.'),
           guard('score @s or.ore matches 18..','El encargo cuesta 18 fichas.'),*ask(ins),*take(ins),
           'scoreboard players remove @s or.ore 18',give(k),say('Encargo completado.'))
    fn('orders',*market)
    fn('repair',SHOP,guard('items entity @s weapon.mainhand *[custom_data~{origins:{gear:1b}},damage~{damage:{min:1}}]','Sostén una pieza de equipo dañada.'),
       *ask({4100:1,4110:1}),'execute store success score @s or.ready run item modify entity @s weapon.mainhand origins:repair',
       guard('score @s or.ready matches 1','No se pudo reparar.'),*take({4100:1,4110:1}),say('Equipo restaurado.'))
    fn('supply',SHOP,*ask({4110:1}),*take({4110:1}),'give @s arrow 24','scoreboard players add @s or.j1 1',say('Carpentry · 24 flechas'))
    functions['menu'].extend([test('temp',118,call('supply')),test('temp',119,call('repair'))])
    functions['desk'].append(menu(button('24 flechas',118,'Carpentry · 1 Listón I'),button('Reparar equipo',119,'1 Lingote I y 1 Listón I · Sostén la pieza dañada.')))
    functions['desk'] += [menu(button('Recetario',97),button('Encargos III',98),button('Reponer tijeras',99))]
    functions['guide'].append(menu(button('Recetas de la familia',97),button('Ruta inicial',117)))
    fn('replacement',SHOP,'execute store result score @s or.count run clear @s shears[custom_data~{origins:{skin:1b}}] 0',
       guard('score @s or.count matches 0','Ya tienes tijeras.'),next(x for x in functions['starter'] if 'shears[' in x))
    functions['menu'].extend([test('temp',97,call('cards')),test('temp',98,call('orders')),test('temp',99,call('replacement')),
        *(test('temp',140+i,call('order/'+str(i))) for i in range(8))])
    for r in range(3):
        route=[say('Primera expedición · '+REALMS[r])]
        for k,tip in [('trail','Cobre, madera y lino'),('brook','Pesca'),('pasture','Estudia una familia'),('camp','Taller y puesto de viaje'),('mine','Desciende por la galería')]:
            a,h,b=here(r,k)
            route.append(say(f'{PLACES[k][1][r]} · {a}, {h+1}, {b} · {tip}','aqua'))
        route.append(say('Taller central en 0 / 71 / 21. Vuelve por el sendero.'))
        route.append(menu(button('Guía',1),button('Oficios',82)))
        fn('route/'+str(r),*route)
    fn('route',*(test('realm',r+1,call('route/'+str(r))) for r in range(3)))
    functions['menu'].append(test('temp',117,call('route')))
