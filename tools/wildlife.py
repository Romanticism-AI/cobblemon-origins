"""Quarter-second behavior loop for marked encounters and dungeon alphas."""
from economy import *

def behavior():
    functions['load'].extend(['scoreboard objectives add or.bite dummy','scoreboard objectives add or.angry dummy'])
    functions['tick'].extend([
      'execute if score #hud or.clock matches 0 as @e[type=cobblemon:pokemon,tag=or.wild,tag=!or.bound,tag=!or.passive] at @s if entity @a[distance=..20,gamemode=adventure,tag=or.six] run function origins:ai/think'])
    # Stop at walls and cliff edges. Traversal is local and never warps to a victim.
    for path,step in [('forward',.52),('back',-.65),('charge',.69)]:
        fn('ai/'+path,f'execute rotated ~ 0 positioned ^ ^ ^{step} run function origins:ai/step')
    fn('ai/step',
       'execute if block ~ ~ ~ #origins:passable if block ~ ~1 ~ #origins:passable unless block ~ ~-1 ~ air run return run tp @s ~ ~ ~ ~ ~',
       'execute if block ~ ~ ~ air if block ~ ~1 ~ air if block ~ ~-1 ~ air unless block ~ ~-2 ~ air run return run tp @s ~ ~-1 ~ ~ ~',
       'execute unless block ~ ~ ~ #origins:passable if block ~ ~1 ~ air if block ~ ~2 ~ air run tp @s ~ ~1 ~ ~ ~')
    player='@p[gamemode=adventure,tag=or.six,distance=..'
    def target(d):return player+str(d)+']'
    def act(d,path):
        return f'execute facing entity {target(d)} feet run function origins:ai/{path}'
    fn('ai/think',test('bite','1..','scoreboard players remove @s or.bite 1'),
       test('angry','1..','scoreboard players remove @s or.angry 1'),
       'execute if entity @s[tag=or.evasive] run return run '+act(6,'back'),
       'execute if entity @s[tag=or.hostile] run return run function origins:ai/hunt',
       'execute if entity @s[tag=or.territorial] run function origins:ai/guard')
    fn('ai/guard','execute if entity '+target(4)+' run '+put('angry',20),
       'execute if data entity @s {HurtTime:0s} unless score @s or.angry matches 1.. run return 0',
       'execute unless data entity @s {HurtTime:0s} run '+put('angry',24),
       test('angry','1..','execute if entity '+target(8)+' run function origins:ai/hunt'))
    fn('ai/hunt','execute if entity '+target(2.1)+' run return run function origins:ai/melee',
       'execute if entity @s[tag=or.champion] run return run '+act(20,'charge'),act(12,'forward'))
    # Check the middle block before a short strike so a solid wall stops contact.
    fn('ai/melee',test('bite','1..','return 0'),
       'execute facing entity '+target(2.1)+' feet rotated ~ 0 positioned ^ ^ ^0.96 unless block ~ ~ ~ #origins:passable run return 0',
       put('bite',8),'particle minecraft:angry_villager ~ ~1.25 ~ 0.1 0.1 0.1 0 2',
       'execute if entity @s[tag=or.champion] run return run damage '+target(2.1)+' 4 minecraft:mob_attack by @s',
       'execute if entity @s[tag=or.hostile] run return run damage '+target(2.1)+' 2 minecraft:mob_attack by @s',
       'damage '+target(2.1)+' 1 minecraft:mob_attack by @s')
    functions['boss/keep'].append(call('ai/think'))

def shrines():
    functions['menu'].append(test('temp',187,call('shrine')))
    functions['guide'].append(menu(button('Altar de mi reino',187)))
    fn('shrine',*(test('realm',r+1,call('shrine/'+str(r))) for r in range(3)))
    for r,name in enumerate(REALMS):
        x,y,z=here(r,'altar')
        lines=[say(f'Altar de {name} · {x} / {y+1} / {z}','aqua'),
               guard(f'entity @e[tag=or.altar{r},distance=..9]','Acércate a la ruina de tu reino.')]
        for j,key in enumerate(BOSSES):
            a,h,b=here(r,'mine' if j==0 else key)
            text=f'Nv. {LEVELS[j]} · {ALPHAS[r][j]} · {a} / {h+1} / {b}. '+TRIALS[r][j]
            lines.append(test('wins',j,'return run '+say(text,'gold')))
        fn('shrine/'+str(r),*lines,guard('score @s or.wins matches 3..','Faltan desafíos.'),
           'execute if entity @s[tag=or.consecrated] run return run '+say('Tu ofrenda ya protege este valle.'),
           'tag @s add or.consecrated','scoreboard players add @s or.ore 24',
           'playsound minecraft:block.beacon.activate player @s ~ ~ ~ 0.8 1',
           'particle minecraft:happy_villager ~ ~1 ~ 1.5 1 1.5 0 50',
           say('Juramento de '+name+' · Tres victorias. Recibes 24 fichas por tu primera ofrenda.','gold'))


def guardians():
    shrines()
    fn('challenge',*(f'execute if entity @e[tag=or.boss{i},distance=..8] run return run function origins:boss/start{i}' for i in range(9)),say('Acércate al círculo del alfa.'))
    for i in range(9):
        r,j=divmod(i,3)
        a,h,b=here(r,BOSSES[j])
        name=BOSS_NAMES[r][j]
        mon=ALPHAS[r][j].lower()
        sx,_,sz=boss_spawn(r,j)
        for k in (0,1):
            mark=f'or.res{i}_{k}'
            prior=f',tag=or.res{i}_0' if k else ''
            functions['tick'].append(f'execute if score #hud or.clock matches 0 as @e[tag={mark}] at @s as @a[tag=!{mark}{prior},distance=..3,gamemode=adventure,scores={{or.realm={r+1},or.lv={LEVELS[j]}..,or.wins={j}..}}] run function origins:res/{i}_{k}')
            fn(f'res/{i}_{k}',f'tag @s add {mark}',say(name+' · Resonador '+str(k+1)+' activado.','aqua'),
               'playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 0.8 1')
        # Use a separate boss tag. Never award ordinary drops, allow study or take a player's companion.
        selector='@e[type=cobblemon:pokemon,tag=!or.wild,tag=!or.bound,tag=!or.champion,distance=..1.45,limit=1,sort=nearest,nbt={Pokemon:{Species:"cobblemon:'+mon+'",PokemonData:["uncatchable"],PokemonOriginalTrainerType:"NONE"}}]'
        new='@e[type=cobblemon:pokemon,tag=or.champion'+str(i)+',distance=..2,limit=1]'
        fn(f'boss/start{i}',guard(f'score @s or.realm matches {r+1}','Este alfa custodia otro reino.'),
           guard(f'score @s or.lv matches {LEVELS[j]}..','Necesitas nivel '+str(LEVELS[j])+'.'),
           guard(f'score @s or.wins matches {j}..','Vence primero al alfa anterior.'),
           guard(f'entity @s[tag=or.res{i}_0,tag=or.res{i}_1]','Activa ambos resonadores. '+TRIALS[r][j]),
           'execute if entity @e[tag=or.champion,distance=..40] run return run '+say('Ya hay un desafío en curso.'),
           f'execute if entity @e[tag=or.boss{i},scores={{or.wait=1..}},distance=..8] run return run '+say('El altar recupera energía.'),
           f'execute positioned {sx+.5} {h+1} {sz+.5} run function origins:boss/birth{i}')
        fn(f'boss/birth{i}',f'function origins:encounter/spawn {{species:"{mon}",level:{[9,15,22][j]}}}',
           guard('entity '+selector,'El alfa no pudo aparecer. Vuelve a intentarlo.'),
           f'tag {selector} add or.champion{i}',f'tag {new} add or.champion',f'tag {new} add or.hostile',
           f'execute as {new} at @s run function origins:boss/prepare{i}',
           f'scoreboard players set @e[tag=or.boss{i},distance=..8] or.wait 1200',say(name))
        label=json.dumps(dict(text=name,color='gold'),ensure_ascii=False)
        fn(f'boss/prepare{i}',"data merge entity @s {CustomName:'"+label+"',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:1b,Pokemon:{ScaleModifier:1.45f}}",
           f'attribute @s minecraft:generic.max_health modifier add origins:alpha {[32,60,94][j]} add_value',
           'effect give @s instant_health 1 7 true','effect give @s glowing infinite 0 true',
           put('idle',0),put('pulse',0),put('bite',4))
        fn(f'boss/win{i}',f'advancement revoke @s only origins:boss/win{i}',
           f'execute positioned {a} {h+1} {b} as @a[tag=or.res{i}_0,tag=or.res{i}_1,distance=..24,scores={{or.realm={r+1},or.lv={LEVELS[j]}..,or.wins={j}..}},gamemode=adventure] run function origins:boss/reward{i}')
        fn(f'boss/reward{i}',test('wins',j,put('wins',j+1)),give(4027,j+1),'scoreboard players add @s or.ore '+str(6+6*j),call('progress'),
           say(name+' · '+('El huevo permanece en letargo.' if j==2 else 'Sello recuperado.')),
           'effect give @s glowing 15 0 true' if j==2 else '')
        fn(f'boss/keep{i}',f'execute positioned {a} {h+1} {b} unless entity @s[distance=..14] run tp @s {a+.5} {h+1} {b+.5}')
    fn('boss/keep',*(f'execute if entity @s[tag=or.champion{i}] run function origins:boss/keep{i}' for i in range(9)))
