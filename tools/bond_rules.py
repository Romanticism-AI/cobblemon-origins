"""Player-executed shared Bond prototype using the existing slot-5 entry point."""
QUICK_ATTACK_ROOTS = frozenset(('Pidgey', 'Rattata', 'Fletchling', 'Scyther', 'Taillow'))
QUICK_ATTACK_STEPS = 16  # quarter-block samples; never jump across obstacles
QUICK_ATTACK_WIDTH = 1.2
QUICK_ATTACK_WINDUP = 5  # game ticks
QUICK_ATTACK_COOLDOWN = 160


def install_prototypes(fn, say, menu, button, put, test, guard, call, sid, functions, families, playable):
    assert QUICK_ATTACK_ROOTS <= playable
    ids={species:sid(family,species) for family in families.values()
         for species in family['stages'].split(',') if species in QUICK_ATTACK_ROOTS}
    assert len(ids)==len(QUICK_ATTACK_ROOTS)
    # The regular slot requires level 2+, a valid pact, 10% bond and no slot cooldown.
    for species,n in ids.items():
        functions['special/' + str(n)] = [call('bond/quick_attack')]
        functions['show/' + str(n)][0] = menu(
            button('5 · Quick Attack', 45), species+' · hasta 4 bloques hacia la mirada · 8 s base')
    functions['load'].extend(('scoreboard objectives add or.qa_until dummy',
                               'scoreboard objectives add or.qa_bond dummy',
                               'scoreboard players add #qa_tick or.clock 0',
                               *(f'scoreboard objectives add or.qa_u{i} dummy' for i in range(4))))
    # Track deadlines against server ticks so a disconnected character cannot save a queued strike.
    functions['tick'][0:0]=[
        'scoreboard players add #qa_tick or.clock 1',
        'execute as @a[tag=or.qa_pending] if score @s or.qa_until < #qa_tick or.clock run tag @s remove or.qa_pending',
        'execute as @a[tag=or.qa_pending] if score @s or.qa_until = #qa_tick or.clock at @s run function origins:bond/qa_resolve',
    ]
    fn('bond/quick_attack',
       'execute if entity @s[tag=or.qa_pending] run return run '+say('Quick Attack ya se está preparando.','yellow'),
       'scoreboard players operation @s or.qa_bond = @s or.mate',
       *(f'scoreboard players operation @s or.qa_u{i} = @s or.uuid{i}' for i in range(4)),
       'scoreboard players operation @s or.qa_until = #qa_tick or.clock',
       f'scoreboard players add @s or.qa_until {QUICK_ATTACK_WINDUP}',
       'tag @s add or.qa_pending',say('Quick Attack · Preparando','aqua'))
    fn('bond/qa_resolve',
       'tag @s remove or.qa_pending',
       guard('score @s or.qa_bond = @s or.mate','El vínculo ya no es el mismo.'),
       *(guard(f'score @s or.qa_u{i} = @s or.uuid{i}','El ejemplar del vínculo cambió.') for i in range(4)),
       guard('score @s or.bond matches 10..','Tu vínculo ya no es elegible.'),
       guard('score @s or.cd5 matches 0','Habilidad en espera.'),
       'execute unless entity @s[gamemode=!spectator,nbt=!{Health:0.0f}] run return 0',
       *(test('mate',n,'return run '+call('bond/qa_sweep')) for n in ids.values()))
    # Check standing AABB at center and corners on each sample. Radius 0.6 creates a 1.2-wide swept path.
    points = (('~', '~'), ('~-.3', '~-.3'), ('~-.3', '~.3'), ('~.3', '~-.3'), ('~.3', '~.3'))
    floors = ('water', 'lava', 'powder_snow', 'fire', 'soul_fire', 'cactus', 'magma_block')
    checks = [
        f'execute unless block {x} {y} {z} #origins:dash_air run return 0'
        for x, z in points for y in ('~', '~1', '~1.8')]
    checks += [f'execute if block ~ ~-1 ~ minecraft:{b} run return 0' for b in floors]
    sample=f'@e[predicate=origins:target,tag=!or.bound,distance=..{QUICK_ATTACK_WIDTH/2:g}]'
    fn('bond/dash_step',
       'execute unless loaded ~ ~ ~ run return 0',
       *checks, 'execute if block ~ ~-1 ~ #origins:dash_air run return 0',
       'tp @s ~ ~ ~', put('ready', 1),
       f'tag {sample} add or.target',
       'scoreboard players remove @s or.roll 1',
       'execute if score @s or.roll matches 1.. positioned ^ ^ ^0.25 run function origins:bond/dash_step')
    # Preserve talent/stat logic while keeping the approved dash physical, not vanilla magic.
    fn('damage_physical',*(line.replace('minecraft:magic','minecraft:player_attack')
                          for line in functions['damage']))
    clear='tag @e[tag=or.target,distance=..9] remove or.target'
    fn('bond/qa_sweep',clear,put('ready',0),put('roll',QUICK_ATTACK_STEPS),
       # Moving the execute position without mutating the entity yaw/pitch keeps the sweep level.
       'execute at @s rotated ~ 0 positioned ^ ^ ^0.25 run function origins:bond/dash_step',
       guard('score @s or.ready matches 1','Quick Attack necesita suelo transitable delante.'),
       'tag @s add or.caster',put('cd5',QUICK_ATTACK_COOLDOWN),put('hp',4),
       'execute at @s if entity @e[tag=or.target,distance=..9] run function origins:damage_physical',
       call('build/cd5'),
       'tag @s remove or.caster',
       clear,say('Quick Attack','aqua'))
