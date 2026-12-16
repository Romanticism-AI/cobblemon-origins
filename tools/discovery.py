"""Personal discoveries, dungeon seals and biome announcements, entirely server-side."""
from economy import *

COLORS=['aqua','yellow','gold','green']
def banner(name,kind,color,stay=40):
    # Empty title keeps the place in the smaller subtitle band, clear of the combat action bar.
    def line(channel,value):
        return 'title @s '+channel+' '+json.dumps(value,ensure_ascii=False)
    return [f'title @s times 5 {stay} 10',line('subtitle',[dict(text=kind+'  ·  ',color='white'),dict(text=name,color=color)]),line('title',dict(text=' '))]

def lookup(axis):
    # A balanced binary dispatch evaluates at most eight comparisons per axis.
    def tree(lo,hi):
        if lo==hi:return put('cut',CUTS[axis][lo])
        m=(lo+hi)//2
        path=f'discover/{axis}/{lo}_{hi}'
        fn(path,test('p'+axis,'..'+str((m-127)*16-1),'return run '+tree(lo,m)),tree(m+1,hi))
        return call(path)
    return tree(0,255)

def discovery():
    keys='px pz cut zone area last disc vault muted silence'.split()
    functions['load'].extend('scoreboard objectives add or.'+k+' dummy' for k in keys)
    functions['starter'].extend(put(k,-1 if k in ('zone','last') else 0) for k in keys)
    functions['starter'].append(menu('Exploración ',button('Diario',180),button('Avisos',181)))
    functions['tick'].insert(0,'execute store result score #day or.clock run time query daytime')
    functions['tick'].append('execute if score #hud or.clock matches 0 as @a[tag=or.six,gamemode=adventure] at @s if dimension minecraft:overworld run function origins:discover/check')
    functions['guide'].append(menu(button('Diario de campo',180),button('Avisos de lugar',181)))
    def trigger(i,path):functions['menu'].append(test('temp',i,call(path)))
    trigger(180,'discover/book')
    trigger(181,'discover/toggle')
    fn('discover/toggle',test('muted',1,'return run function origins:discover/on'),put('muted',1),say('Avisos silenciados. El diario sigue registrando hallazgos.'))
    fn('discover/on',put('muted',0),say('Avisos de territorio y descubrimiento activos.'))
    fn('discover/area',
       put('area',3),'execute positioned 0.5 ~ 0.5 if entity @s[distance=..72] run return 0',
       'execute store result score @s or.px run data get entity @s Pos[0]',
       'execute store result score @s or.pz run data get entity @s Pos[2]',
       lookup('x'),'execute if score @s or.pz < @s or.cut run return run '+put('area',0),
       lookup('z'),'execute if score @s or.px < @s or.cut run return run '+put('area',1),put('area',2))
    marker='@e[type=marker,tag=or.discovery,distance=..64,sort=nearest,limit=1]'
    fn('discover/check',test('silence','1..','scoreboard players remove @s or.silence 1'),
       call('discover/area'),'execute unless score @s or.area = @s or.zone run function origins:discover/cross',
       f'execute if entity {marker} run return run function origins:discover/near with entity {marker} data',put('last',-1))
    fn('discover/near','$function origins:discover/spot/$(idx)')
    fn('discover/cross','scoreboard players operation @s or.zone = @s or.area',test('muted',1,'return 0'),
       *(test('zone',r,call('discover/realm/'+str(r))) for r in range(4)))
    for r,name in enumerate([*REALMS,'Tres Alas']):
        fn('discover/realm/'+str(r),*banner(name,['Nieve','Raíces','Ceniza','Santuario'][r],COLORS[r],24))
    for i,d in enumerate(LANDMARKS):
        r=d['r']
        k=d['site']
        tag='or.found'+str(i)
        cave=d.get('extra')=='vault'
        label=('Alfa' if k in BOSSES else 'Coto' if d['hunt'] else 'Bóveda' if cave else 'Hábitat' if d.get('extra')=='wild' else 'Linde' if d.get('extra') else 'Ruina' if k=='hub' else REALMS[r])
        x,y,z=d['pos']
        # Separate radii for entry and exit. Deep chambers require the player underground.
        radius=12 if k=='deep' else 56 if d.get('extra')=='wild' else 25
        lines=[f'execute positioned {x+.5} {y+1} {z+.5} unless entity @s[distance=..{radius+6}] run return run '+put('last',-1)]
        if cave:lines.append('execute if entity @s[tag=!or.solved'+str(i)+'] run function origins:discover/seals/'+str(i))
        fn('discover/spot/'+str(i),*lines,test('last',i,'return 0'),
           f'execute positioned {x+.5} {y+1} {z+.5} unless entity @s[distance=..{radius}] run return 0',
           put('last',i),f'execute unless entity @s[tag={tag}] run return run function origins:discover/first/{i}',
           test('muted',1,'return 0'),test('silence','1..','return 0'),put('silence',16),*banner(d['name'],label,COLORS[r],22))
        detail=d['desc']
        if d["hunt"]:detail+=" " + 'Coto de '+d['hunt'].title()+' · /trigger origins set 131'
        if cave:detail+=' Baja por la escalera del sur. Pisa las dos luces y vuelve al oro.'
        if k in BOSSES:
            j=BOSSES.index(k)
            detail+=f' Nv. {LEVELS[j]} · {ALPHAS[r][j]}. '+TRIALS[r][j]+' /trigger origins set 84'
        if k=='mine':detail+=' Nv. 3. '+TRIALS[r][0]
        if k=='altar':detail+=' /trigger origins set 187'
        fn('discover/first/'+str(i),f'tag @s add {tag}','scoreboard players add @s or.disc 1',
           test('muted',1,'return 0'),put('silence',16),*banner(d['name'],'✦ '+label,COLORS[r]),say(detail,'aqua'))
        if not cave:continue
        cmd=[]
        for side,(a,h,b) in enumerate(seals(d)):
            part=f'or.key{i}_{side}'
            cmd.append(f'execute positioned {a+.5} {h+1} {b+.5} if entity @s[distance=..2.4,tag=!{part}] run function origins:discover/key/{i}_{side}')
            fn(f'discover/key/{i}_{side}',f'tag @s add {part}',say('Sello '+['oeste','este'][side]+' recuperado. Con ambos, pisa la piedra de oro.','green'))
        fn('discover/seals/'+str(i),*cmd,f'execute positioned {x+.5} 61 {z-5.5} if entity @s[distance=..2.4,tag=or.key{i}_0,tag=or.key{i}_1] run function origins:discover/solved/{i}')
        fn('discover/solved/'+str(i),f'tag @s add or.solved{i}','scoreboard players add @s or.vault 1','scoreboard players add @s or.ore 6',
           say('Memoria recuperada · '+d['name']+' · +6 fichas','green'),say(MEMORIES[k],"gray"),
           test('vault',9,'return run function origins:discover/master'))
    fn('discover/master','tag @s add or.archivist',say('Archivista de las Tres Alas · nueve memorias recuperadas.'))
    header=menu('Diario · ',score('disc'),f' / {len(LANDMARKS)} lugares   ·   ',score('vault'),' / 9 memorias')
    pages=[]
    for r,label in enumerate(REALMS+['Tres Alas']):
        group=[(i,d) for i,d in enumerate(LANDMARKS) if d['r']==r and not d.get('extra')]
        pages.extend((label,group[j:j+8]) for j in range(0,len(group),8))
    for cat,label in [('vault','Bóvedas'),('edge','Lindes')]:
        pages.append((label,[(i,d) for i,d in enumerate(LANDMARKS) if d.get('extra')==cat]))
    wild=[(i,d) for i,d in enumerate(LANDMARKS) if d.get('extra')=='wild']
    pages.extend(('Hábitats',wild[j:j+6]) for j in (0,6))
    fn('discover/book',header,*(menu(*[button(pages[i][0]+' '+str(i+1),200+i) for i in range(j,min(j+3,len(pages)))]) for j in range(0,len(pages),3)),
       'execute if entity @s[tag=or.archivist] run '+say('✦ Archivista de las Tres Alas','green'),menu(button('Alternar avisos',181)))
    for p,(section,entries) in enumerate(pages):
        commands=[header]
        for i,d in entries:
            direction,dist=bearing(d)
            tag=f'or.found{i}'
            commands.append(f'execute unless entity @s[tag={tag}] run '+say(f'◇ {section} · {direction} de la ruina · '+('cerca' if dist<480 else 'interior' if dist<1050 else 'confín'),'gray'))
            x,y,z=d['pos']
            commands.append(f'execute if entity @s[tag={tag}] run '+menu(dict(text=f'◆ {d["name"]}  {x} / {y+1} / {z}',color=COLORS[d['r']],hoverEvent=dict(action='show_text',contents=d['desc']))))
            if d.get('extra')=='vault':commands.append(f'execute if entity @s[tag=or.solved{i}] run '+menu(dict(text='    ✓ Memoria recuperada',color='green',hoverEvent=dict(action='show_text',contents=MEMORIES[d['site']]))))
        path='discover/page/'+str(p)
        fn(path,*commands,menu(button('Anterior',200+(p-1)%len(pages)),button('Índice',180),button('Siguiente',200+(p+1)%len(pages))))
        trigger(200+p,path)
