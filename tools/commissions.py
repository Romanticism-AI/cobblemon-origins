"""Twelve explicit crafts. Field research, bond advancement and item ownership are independent."""
from economy import *
from server import species,sid
from cosmetics import NS

def gear_stack(d):
    fields=f'gear:1b,work:"{d["id"]}",grade:{d["grade"]},species:{d["n"]},slot:"{d["cat"]}"'
    stack=d['base']+'[custom_data={origins:{'+fields+'}},custom_model_data='+str(d['model'])
    def component(s,c):
        return json.dumps(dict(text=s,color=c,italic=False),ensure_ascii=False,separators=(',',':'))
    stack+=",custom_name='"+component(d['name'],['aqua','light_purple','gold'][d['grade']-1])+"'"
    import textwrap
    lore=[component(d['species']+' · '+d['profession'],'dark_aqua')]+[component(x,'gray') for x in textwrap.wrap(d['perk'],37)]
    stack+=",lore=["+','.join("'"+s+"'" for s in lore)+"]"
    if d['cat']=='armor':
        stack+=',trim={material:"minecraft:quartz",pattern:"'+NS+':'+d['id']+'"}'
        if d['base'].startswith('leather'):
            stack+=',dyed_color='+str(0x145364 if d['kind']=='cloak' else 0x213958)
    if d['base'] in ('prismarine_shard','blaze_rod','stick'):stack+=',max_stack_size=1'
    return 'minecraft:'+stack+']'

def collection():
    functions['load'].append('scoreboard objectives add or.attuned dummy')
    functions['starter'].append(put('attuned',0))
    functions['release'].append(put('attuned',0))
    # Standard, non-bindable and fished final forms can each unlock the corresponding pattern.
    overview=[say('Taller de las Tres Coronas · 12 diseños'),say('Estudia un miembro de la familia una vez. Pulsa una pieza para ver su ficha.','gray')]
    names={d['id']:d for d in GEAR}
    for i,d in enumerate(GEAR):
        key=d['id']
        rank=d['level']
        tag='or.pattern_'+key
        n=d['n']
        f=FAMILY[d['family']]
        for s in f['wild'].split(','):
            lines=functions['study/'+s.lower()]
            ix=next(j for j,x in enumerate(lines) if 'or.study ' in x)
            lines[ix+2:ix+2]=['execute unless entity @s[tag='+tag+'] run '+say('Diseño aprendido · '+d['name'],'green'),'tag @s add '+tag]
        command=d['command']
        if i%4==0:overview.append(say(d['realm'],'aqua'))
        if i%2==0:overview.append(menu(*(button(m['name'],m['command']+20,m['species']+' · '+m['perk']) for m in GEAR[i:i+2])))
        fn('catalog/'+key,say(d['name']+' · '+d['species']+' · Nv. '+str(rank)),say(d['intent'],'gray'),
           say(d['perk'],'aqua'),say(d['profession']+' · '+describe(d['cost']),'white'),
           'execute unless entity @s[tag='+tag+'] run '+say('Estudia la familia de '+f['stages'].split(',')[0]+'.','red'),
           menu(button('Fabricar',command),button('Catálogo',97)))
        fn('builditem/'+key,SHOP,guard('entity @s[tag='+tag+']','Estudia primero la familia de '+f['stages'].split(',')[0]+'.'),
           guard('score @s or.lv matches '+str(rank)+'..','Requiere nivel '+str(rank)+'.'),
           *ask(d['cost']),'execute store success score @s or.ready run give @s '+gear_stack(d)+' 1',
           guard('score @s or.ready matches 1','No se completó el trabajo.'),*take(d['cost']),
           'scoreboard players add @s or.j'+str(JOBS.index(d['profession']))+' 1',say(d['name']+' · +1 práctica de '+d['profession'],'green'))
        functions['menu']+=[test('temp',command+20,call('catalog/'+key)),test('temp',command,call('builditem/'+key))]
    # Later stages from pools can be studied, but cannot bypass evolution via a direct pact.
    for f in FAMILY.values():
        root=functions['study/'+f['wild'].split(',')[0].lower()]
        for mon in f['stages'].split(','):
            if 'study/'+mon.lower() in functions:continue
            i=next(j for j,x in enumerate(root) if 'or.study ' in x)
            fn('study/'+mon.lower(),*root[:i+1],*(x for x in root if 'or.pattern_' in x),
               say('Estudio de '+mon+'. El pacto inicial se realiza con un ejemplar del hábitat familiar.'))
    fn('cards',*overview,menu(button('Componentes',81),button('Sintonía',89)))
    def worn(key,slot):
        return 'if items entity @s '+slot+' minecraft:'+names[key]['base']+'[custom_data~{origins:{work:"'+key+'"}}]'
    def check(key,slot,cmd):return 'execute '+worn(key,slot)+' run '+cmd
    main='weapon.mainhand'
    fn('accessories',put('boost',0),
       check('spur',main,'execute if predicate origins:sneaking run effect give @s jump_boost 2 0 true'),
       check('float','armor.feet','execute if block ~ ~ ~ water run effect give @s dolphins_grace 2 0 true'),
       check('breakwater','weapon.offhand','execute if predicate origins:sneaking run effect give @s resistance 2 0 true'),
       check('vigil',main,'effect give @e[type=cobblemon:pokemon,tag=or.wild,tag=!or.bound,distance=..9,sort=nearest,limit=4] glowing 2 0 true'),
       check('needle','inventory.0','execute if entity @s[tag=or.six] run function origins:survey'),
       *(check('beacon',slot,'effect give @s night_vision 13 0 true') for slot in ['hotbar.6','hotbar.7']),
       check('dune','armor.chest','execute store result score @s or.life run data get entity @s Health 10'),
       check('dune','armor.chest',test('life','..80','effect give @s resistance 2 0 true')),
       check('ember','hotbar.8','execute if predicate origins:burning run effect give @s fire_resistance 2 0 true'),
       check('thermal','armor.chest','execute if predicate origins:sneaking if entity @s[nbt={OnGround:0b}] run effect give @s slow_falling 1 0 true'))
    fn('survey',*(f'execute at @e[type=interaction,tag=or.n{i},distance=..12] if block ~ ~ ~ {NODES[i][3]} run particle minecraft:electric_spark ~ ~1.2 ~ .14 .12 .14 .015 3 force @s' for i in range(3)))
    for k,e in [('loom','slowness 2 0'),('molt','weakness 3 0')]:
        functions['damage'].insert(0,check(k,main,'effect give @e[tag=or.target,tag=!or.bound,predicate=origins:target,distance=..32] '+e+' true'))
    fn('access',SHOP,guard('score @s or.mate matches 1..','Establece un vínculo primero.'),
       save('id','mate'),dynamic('tuning'))
    fn('tuning','$function origins:tuning/$(id)')
    for mon in species:
        n=sid(FAMILY[species[mon]['family']],mon)
        functions['special/'+str(n)].insert(-1,check('briar',main,'effect give @a[tag=or.six,distance=..6,gamemode=!spectator] regeneration 4 0 true'))
        fn('tuning/'+str(n),say('Sintonía de '+mon+' · '+CAT[n]['name']),
           say('Aporta una unidad para potenciar la técnica 3 y la especial ofensiva de esta etapa. La sintonía se pierde al evolucionar o liberar.','gray'),
           menu(button('Confirmar',186),button('Volver',5)))
        fn('attune/'+str(n),guard('score @s or.attuned matches 0','Ya has sintonizado esta etapa.'),
           *ask({n:1}),*take({n:1}),put('attuned',n),say('Sintonía de '+mon,'aqua'))
    fn('attune','$function origins:attune/$(id)')
    fn('confirm',SHOP,guard('score @s or.mate matches 1..','Sin vínculo.'),save('id','mate'),dynamic('attune'))
    functions['menu'].append(test('temp',186,call('confirm')))
