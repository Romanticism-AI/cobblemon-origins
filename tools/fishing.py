"""One cast -> one school -> one encounter. All selectors run synchronously per bobber."""
from economy import *

def fish():
    schools={(r['id'],r['catch']) for r in DATA if 'catch' in r}
    info={d['s']:(n,d) for n,d in SPEC.items()}
    assert len(schools)>30
    # A marked rod can only earn one encounter, even when the float drifts between pools.
    pool='@e[type=marker,tag=or.pool,sort=nearest,limit=1,distance=..1.38]'
    active='@e[type=marker,tag=or.origin,limit=1,distance=..1.5]'
    bob='@e[tag=or.float,limit=1,distance=..1.5]'
    functions['tick'] += [
      'scoreboard players remove @e[type=marker,tag=or.pool,scores={or.respawn=1..}] or.respawn 1',
      'execute if score #hud or.clock matches 0 as @e[type=marker,tag=or.pool] at @s unless score @s or.respawn matches 1.. if entity @a[distance=..30] run function origins:fish/ripple',
      *('execute as @e[type='+kind+',tag=!or.cast] at @s if entity '+pool+' positioned ~ ~-0.35 ~ if block ~ ~ ~ water run function origins:fish/float' for kind in ('minecraft:fishing_bobber','cobblemon:poke_bobber'))]
    fn('fish/ripple','particle minecraft:bubble ~ ~-0.3 ~ .29 .11 .29 0.025 5',
       'particle minecraft:splash ~ ~ ~ .23 0 .23 .02 3',
       *('execute if entity @s[tag=or.n'+str(i)+'] run particle minecraft:dust{color:'+c+',scale:0.65} ~ ~0.08 ~ .31 .03 .31 0 3' for i,c in enumerate(['[0.23,1.0,0.68]','[0.31,0.68,1.0]','[0.85,0.46,1.0]'],9)))
    fn('fish/float','tag @s add or.float','tag @s add or.cast','tag '+pool+' add or.origin',
       'execute at '+pool+' on origin if entity @s[type=player,tag=or.six,gamemode=!spectator,distance=..30] run function origins:fish/claim',
       'tag '+pool+' remove or.origin','tag @s remove or.float','kill @s')
    # No nearest-player fallback. With native rods the profession rank comes from experience.
    checks=['execute if score '+active+' or.respawn matches 1.. run return run '+say('El remolino se ha disipado.','gray'),
            'execute if entity @e[type=cobblemon:pokemon,distance=..1.6] run return run '+say('Hay un ejemplar sobre el anzuelo.','gray'),
            guard('score @s or.dur3 matches 1..','Repara el sedal en el taller.'),put('rank3',0)]
    for t in range(3):
        checks.extend([f'execute if items entity @s weapon.mainhand minecraft:fishing_rod[custom_data~{{origins:{{tool:3,rank:{t+1}}}}}] run '+put('rank3',t+1),
          'execute if entity '+bob.replace('[','[type=cobblemon:poke_bobber,')+' if score @s or.g3 matches '+str([0,6,16][t])+'.. run '+put('rank3',t+1)])
    for i in range(9,12):
        checks.append('execute if entity '+active.replace('[','[tag=or.n'+str(i)+',')+' run return run function origins:fish/grade'+str(i))
        fn('fish/grade'+str(i),guard(f'score @s or.rank3 matches {i-8}..',f'Usa la caña del oficio de grado {i-8} o una Poké Rod con suficiente experiencia.'),
           guard('score @s or.g3 matches '+str([0,6,16][i-9])+'..','Falta experiencia de pesca.'),
           *(('execute if entity '+active.replace('[','[tag=or.catch_'+s.lower()+',')+f' run return run function origins:fish/land/{i}_{s.lower()}') for j,s in sorted(schools) if i==j))
        # Disable the old material payouts, including direct dispatch paths.
        for action in ('strike','pay','drain'):functions['gather/'+action+str(i)]=['return 0']
    fn('fish/claim',*checks)
    for i,s in sorted(schools):
        n,d=info[s]
        f=d['family']
        target='@e[type=cobblemon:pokemon,distance=..1.55,tag=!or.wild,tag=!or.champion,tag=!or.bound,sort=nearest,limit=1,nbt={Pokemon:{Species:"cobblemon:'+s.lower()+'",PokemonOriginalTrainerType:"NONE",PokemonData:["uncatchable"]}}]'
        fn(f'fish/land/{i}_'+s.lower(),f'function origins:encounter/spawn {{species:"{s.lower()}",level:{[5,10,16][i-9]}}}',
            guard('entity '+target,'El ejemplar escapó. Conservas el uso de la caña.'),
            *(f'tag {target} add or.'+k for k in [f,FAMILY[f]['behavior'],'angled','depth'+str(i),'wild']),
            'scoreboard players set '+active+' or.respawn '+str(NODES[i][-1]*20),
            'scoreboard players remove @s or.dur3 1','scoreboard players add @s or.g3 1',
            'playsound minecraft:entity.fishing_bobber.splash player @s ~ ~ ~ 1 1.2',
            say('¡'+s+'! · Derrota al ejemplar para recuperar '+CAT[n]['name']+'.','aqua'))
    for i in range(9,12):
        name=NODES[i][0]
        def sample(q):
            return item(4000+i).replace('mat:',f'grade:{q},mat:').replace('"'+name+'"','"'+name+' · Q'+str(q)+'"')
        fn('fish/loot'+str(i),'advancement revoke @s only origins:fish/loot'+str(i),
            guard('score @s or.lv matches 1..','Completa el rito.'),'execute store result score @s or.roll run random value 1..100',
            test('g3','6..','scoreboard players add @s or.roll 5'),test('g3','16..','scoreboard players add @s or.roll 7'),
            test('roll','..64','give @s '+sample(1)+' 2'),test('roll','65..90','give @s '+sample(2)+' 3'),
            test('roll','91..','give @s '+sample(3)+' 4'),test('roll','83..',give(4026)))
    # Normal and hooked kill criteria are mutually exclusive. Roll skinning and XP once.
    for s in sorted({s for _,s in schools}):
        n=info[s][0]
        fn('fish/win/'+str(n),'advancement revoke @s only origins:fish/win/'+str(n),
           guard('score @s or.lv matches 1..','Completa el rito.'),give(n),
           'execute store result score @s or.roll run random value 1..100',
           'execute if items entity @s weapon.offhand shears[custom_data~{origins:{skin:1b}}] run function origins:skin/'+str(skin(n)),
           call('progress'))
    functions['prof'].append(menu(button('Pesca regional',185)))
    functions['menu'].append(test('temp',185,call('fish/guide')))
    fn('fish/guide',say('Lanza el flotador a las burbujas. Verde I · Azul II · Violeta III.'),
       say('Caña del oficio en la mano principal o Poké Rod. Grados a 0, 6 y 16 XP. Cada aparición consume un uso y da 1 XP.'),
       say('El jugador que derrota al ejemplar recibe su parte y el material del banco. El agua libre no entrega materiales de oficio.'),
       menu('Pesca ',score('g3'),' · Sedal ',score('dur3'),button('Herramientas',85)))

def awards(pack):
    def kill(nbt):
        return dict(condition='minecraft:entity_properties',entity='this',predicate=dict(type='cobblemon:pokemon',nbt=nbt))
    for i in range(9,12):
        path='fish/loot'+str(i)
        condition=kill('{Tags:["or.wild","or.angled","or.depth'+str(i)+'"]}')
        pack.writestr('data/origins/advancement/'+path+'.json',json.dumps(dict(criteria=dict(win=dict(trigger='minecraft:player_killed_entity',conditions=dict(entity=[condition]))),rewards=dict(function='origins:'+path))))
