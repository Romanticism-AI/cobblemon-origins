"""Compile class actions, branch choices, species effects and cooldowns."""
import re
from cosmetics import rows, ROOT

def combat(fn,say,menu,button,score,put,test,guard,call,save,dynamic,sid,classes,artists,families,species):
    roles=rows('roles')
    variants={r['skill']:r for r in rows('variants')}
    signature={}
    source=(ROOT/'src/main/java/origins/Combat.java').read_text().split('default ->',1)[0]
    for keys,effect in re.findall(r'case (.*?) -> "([a-z]+)";',source):
        for key in re.findall('"([^"]+)"',keys): signature[key]=effect
    group='@a[distance=..6,gamemode=!spectator,tag=or.init]'
    enemy='@e[predicate=origins:target,tag=!or.bound,tag=or.target,distance=..32]'
    def nearby(radius,max_count):
        return f'@e[predicate=origins:target,tag=!or.bound,distance=..{radius},sort=nearest,limit={max_count}]'
    def buff(what,target='@s'):
        return 'effect give '+target+' '+what+' true'
    def hit(what): return buff(what,enemy)
    def apply(cmd): return 'execute as '+enemy+' at @s run '+cmd
    def team(what): return buff(what,group)
    def move(steps):
        return apply('execute facing entity @a[tag=or.caster,limit=1] feet rotated ~ 0 positioned ^ ^ ^'+str(steps)+' if block ~ ~ ~ air if block ~ ~1 ~ air unless block ~ ~-1 ~ air run tp @s ~ ~ ~')
    def expand(r,n):
        return 'execute at @e[tag=or.primary,distance=..24,limit=1] run tag '+nearby(r,n)+' add or.target'
    def area(r,n): return 'tag '+nearby(r,n)+' add or.target'
    def power(n): return f'scoreboard players add @s or.hp {n}'
    def special(effect): return call('effect/'+effect)
    # A short ray stops at solid blocks. Area attacks use the caster or primary impact as centre.
    fn('ray','execute unless block ~ ~ ~ #origins:passable run return 0',
       'particle minecraft:crit ~ ~ ~ 0 0 0 0 1',
       'execute positioned ~ ~-0.8 ~ run tag '+nearby(1.17,1)+' add or.primary',
       'execute if entity @e[tag=or.primary,distance=..2] run return 1',
       'scoreboard players remove @s or.roll 1',
       'execute if score @s or.roll matches 1.. positioned ^ ^ ^0.5 run function origins:ray')
    fn('tree',*(test('class',j,call('tree/'+role.lower())) for j,role in enumerate(classes,1)),
       test('mate','1..',save('id','mate')),test('mate','1..',dynamic('show')),
       menu(button('Volver',1)))
    fn('show','$function origins:show/$(id)')
    for role in classes:
        tree=[say(role+' · Variantes permanentes hasta reasignar. A = 1, B = 2.')]
        for r in roles:
            if r['role']!=role: continue
            idx=int(r['slot'])
            v=variants[r['key']]
            tree.extend([menu(button(r['slot']+' · '+r['name'],40+idx,r['description']),' Nv. '+r['level']+' · '+r['seconds']+' s'),
                         menu('Nv. '+str([2,4,7,10][idx-1]),button('A · '+v['a_name'],49+2*idx,v['a_description']),
                              button('B · '+v['b_name'],50+2*idx,v['b_description']),'  ',score('v'+str(idx)))])
        fn('tree/'+role.lower(),*tree)
    for i in range(1,5):
        for b in (1,2):
            level=[2,4,7,10][i-1]
            fn(f'pick/{48+2*i+b}',guard(f'score @s or.lv matches {level}..',f'Necesitas nivel {level}.'),
               guard(f'score @s or.v{i} matches 0','Ya elegiste la variante.'),put('v'+str(i),b),call('tree'))
    fn('choose',save('n','temp'),dynamic('pick'))
    fn('pick','$function origins:pick/$(n)')
    fn('cast','tag @s add or.caster',
       *(test('temp',40+i,call('slot/'+str(i))) for i in range(1,6)),
       'tag @e[tag=or.target,distance=..48] remove or.target',
       'tag @e[tag=or.primary,distance=..48] remove or.primary','tag @s remove or.caster')
    for i,level in enumerate([1,3,6,9,2],1):
        fn('slot/'+str(i),guard(f'score @s or.lv matches {level}..',f'Necesitas nivel {level}.'),
           guard(f'score @s or.cd{i} matches 0','Habilidad en espera.'),
           put('ready',0),put('tune',0),put('hp',3),save('id','mate'),test('mate','1..',dynamic('check')),
           *( [guard('score @s or.ready matches 1','Necesitas vínculo y arma o armadura de la familia.'),dynamic('special')] if i==5 else
              [test('class',classes.index(r['role'])+1,call('skill/'+r['key'])) for r in roles if int(r['slot'])==i]))
    for path in ('check','special','link'): fn(path,'$function origins:'+path+'/$(id)')
    fx=dict(brasa=[apply('data merge entity @s {Fire:80s}')],escarcha=[hit('slowness 4 2')],
        toxina=[hit('poison 5 0')],choque=[hit('slowness 1 10')],ola=[buff('slow_falling 5 0'),move(-1.5)],
        desarme=[hit('weakness 5 0')],pulso=[power(2),expand(3,3)],drenaje=['execute if entity '+enemy+' run '+buff('instant_health 1 0')],
        barrera=[buff('absorption 5 0')],cura=[buff('regeneration 5 1')],prisa=[buff('speed 5 1')],salto=[buff('jump_boost 6 1')],
        niebla=[buff('invisibility 5 0')],purga=['effect clear @s poison','effect clear @s slowness'],
        empuje=[move(-1)],vigor=[buff('strength 4 0')],coraza=[buff('resistance 5 0')],
        rastreo=[buff('glowing 6 0',nearby(10,8))],raiz=[hit('slowness 3 10')])
    for k,v in fx.items(): fn('effect/'+k,*v)
    fn('damage',test('hp','31..',put('hp',30)),*(test('hp',n,apply(f'damage @s {n} minecraft:magic by @a[tag=or.caster,limit=1]')) for n in range(1,31)))
    for s,t in species.items():
        f=families[t['family']]
        n=str(sid(f,s))
        fam=artists[t['family']]
        z=f['signature']
        effect=signature[z]
        assert effect in fx,(s,z,effect)
        stage=int(n[-1])
        radius,limit,seconds=[(4,3,16),(5,4,18),(6,6,20)][stage-1]
        fn('show/'+n,menu(button('5 · '+z,45),s+' · '+effect+f' · {seconds} s base · {radius} bloques · hasta {limit} enemigos'),
           menu('1 · '+t['action']+'  ',button('Alba · '+t['path_a']+' / '+t['follow_a'],71),
                button('Ocaso · '+t['path_b']+' / '+t['follow_b'],72),'  ',score('path')),
           menu('Vínculo ',score('bond'),' / ',score('cap'),' · Especial con senda al 25% y ambos rasgos al 62%.'))
        def matches(pos,cat):
            return 'execute if items entity @s '+pos+' *[custom_data~{origins:{family:'+str(fam)+',slot:"'+cat+'"}}] run '+put('ready',1)
        fn('check/'+n,matches('weapon.mainhand','weapon'),matches('armor.chest','armor'),matches('armor.feet','armor'),
           'execute if items entity @s weapon.offhand *[custom_data~{origins:{species:'+n+',slot:"charm"}}] run '+put('tune',1))
        link=[test('temp',41,special(t['action'])),test('bond','62..',power(1)),test('bond','94..',power(1))]
        for j,letter in enumerate(['a','b'],1):
            for code,threshold,key in [(42,25,'path_'),(43,50,'follow_'),(44,62,'path_'),(44,62,'follow_')]:
                link.append(test('temp',code,test('path',j,test('bond',str(threshold)+'..',special(t[key+letter])))))
            link.append(test('temp',44,test('path',j,test('bond',100,special(t['path_b' if j==1 else 'path_a'])))))
        perk=dict(Warrior='barrera',Rogue='prisa',Hunter='rastreo',Mage='escarcha',Priest='cura')[f['class']]
        link.append(test('temp',43,test('tune',1,special(perk))))
        fn('link/'+n,*link)
        support=effect in ('cura','purga','barrera','coraza','niebla','prisa')
        particle=dict(water='splash',fire='flame',electric='electric_spark',ice='snowflake',grass='happy_villager',
                      ghost='soul',rock='crit',flying='cloud',dragon='end_rod',psychic='witch').get(t['element'],'enchant')
        modifiers=[test('bond',at,test('path',j,special(t[key+letter])))
                   for key,at in [('path_','25..'),('follow_','62..')] for j,letter in enumerate('ab',1)]
        fn('special/'+n,put('cd5',seconds*20),say(s+' · '+z,'aqua'),put('hp',3+stage),test('tune',1,power(1)),
           area(radius,limit),special(effect),*modifiers,team('regeneration 4 0') if support else call('damage'),
           test('mastery',2,buff('absorption 4 0')),
           test('mastery',4,'effect give @a[distance=..6,gamemode=!spectator,tag=or.six] regeneration 6 0 true'),
           'particle minecraft:'+particle+' ~ ~1 ~ .62 .48 .62 .04 18',call('build/cd5'))
    clear=['effect clear '+group+' poison','effect clear '+group+' slowness']
    fn('relief','execute store result score @s or.life run data get entity @s Health 10',test('life','..99',buff('instant_health 1 0')))
    fn('remedy','execute if data entity @s active_effects[{id:"minecraft:poison"}] run return run '+buff('instant_health 1 0'),
       'execute if data entity @s active_effects[{id:"minecraft:slowness"}] run '+buff('instant_health 1 0'))
    party='execute as '+group+' run function origins:'
    relief=party+'relief'
    base=dict(guard=[area(4,4),buff('resistance 4 0')],bash=[hit('slowness 2 10')],cry=[area(5,8),team('strength 5 0'),hit('weakness 5 0')],
        whirl=[area(4,6),'execute unless score @s or.v4 matches 1 run '+move(-1)],
        cut=[buff('speed 4 0')],poison=[hit('poison 5 1')],smoke=[area(4,6),hit('slowness 3 2'),buff('invisibility 4 0')],
        execute=['execute store result score @s or.roll run data get entity @e[tag=or.primary,limit=1] Health 10',test('roll','..99',power(3))],
        shot=[hit('glowing 6 0'),'execute if entity @e[tag=or.primary,distance=7..] run '+power(2)],
        snare=[hit('slowness 3 10'),expand(3,5),hit('slowness 3 1')],
        retreat=[area(4,6),move(-1),buff('speed 5 1')],volley=['execute unless score @s or.v4 matches 1 run '+expand(4,5)],
        burst=[expand(3,4)],frost=[area(5,8)],barrier=[buff('absorption 6 1'),special('purga')],
        chain=['execute unless score @s or.v4 matches 1 run '+expand(4,4)],
        sanctuary=[team('instant_health 1 0'),buff('regeneration 6 0')],smite=[hit('weakness 4 1')],
        cleanse=[test('v3',1,party+'remedy'),*clear,team('absorption 5 0')],
        blessing=[team('instant_health 1 0'),team('resistance 6 0'),team('regeneration 5 0')])
    modes=dict(ward=[team('absorption 5 0')],riposte=['execute if entity '+enemy+' run '+power(3)],
        splash=[expand(3,4)],relief=[relief],march=[team('speed 5 0'),team('jump_boost 5 0')],
        pull=[move(1)],siphon=['execute if entity '+enemy+' run '+buff('regeneration 5 1')],
        back=['execute if predicate origins:sneaking run '+power(3)],cleave=[expand(3,2)],
        spread=[expand(3,4),hit('poison 5 1')],root=[hit('slowness 3 10')],sprint=[buff('speed 5 1')],
        cloud=[hit('poison 4 0')],finish=[test('roll','100..129',power(3))],
        harvest=[test('roll','..60',buff('instant_health 1 0')),test('roll','..60',put('cd4',140))],
        far=['execute if entity @e[tag=or.primary,distance=10..] run '+power(3)],spreadroot=[hit('slowness 3 10')],
        bleed=[hit('poison 4 0'),hit('weakness 5 0')],scatter=[move(-1),hit('slowness 3 1')],
        focus=[expand(3,2),power(3)],rain=[expand(6,8)],flame=[special('brasa')],implode=[move(1)],
        shatter=['execute if entity @e[tag=or.target,nbt={active_effects:[{id:"minecraft:slowness"}]}] run '+power(2)],
        freeze=[hit('slowness 6 10')],repel=[area(4,6),move(-1),hit('weakness 4 0')],
        overload=[expand(3,2),power(3)],arc=[expand(6,6)],sanctify=[team('regeneration 6 0')],
        atone=[relief],restore=[],fireproof=[team('fire_resistance 7 0')],rescue=[relief,team('regeneration 4 2')],
        zeal=[team('strength 5 0'),team('speed 5 0')])
    modes['break']=[hit('weakness 5 1'),hit('glowing 5 0')]
    ranges=dict(bash=4,cut=3,poison=3,execute=3,shot=13,snare=13,volley=13,burst=8,chain=8,smite=9)
    for r in roles:
        k=r['key']
        i=r['slot']
        v=variants[k]
        cmds=[]
        if k in ranges:
            cmds.extend([put('roll',2*ranges[k]),'execute anchored eyes positioned ^ ^ ^0.5 anchored feet run function origins:ray',
                         guard('entity @e[tag=or.primary,distance=..16]','Apunta a un enemigo visible.'),
                         'tag @e[tag=or.primary,distance=..16] add or.target'])
        cmds.extend([put('cd'+i,20*int(r['seconds'])),say(r['name'],'aqua'),*base[k]])
        for num,b in enumerate('ab',1):
            cmds.extend(test('v'+i,num,c) for c in modes[v[b+'_mode']])
        if k=='frost': cmds.append(hit('slowness 3 10'))
        cmds.append(test('ready',1,dynamic('link')))
        cmds.append(test('ready',1,test('bond',100,'scoreboard players remove @s or.cd'+i+' 20')))
        if k not in ['cry','smoke','retreat','barrier','sanctuary','cleanse','blessing']: cmds.append(call('damage'))
        cmds.append('particle minecraft:enchanted_hit ~ ~1 ~ 0.45 0.4 0.45 0.1 12')
        fn('skill/'+k,*cmds)
