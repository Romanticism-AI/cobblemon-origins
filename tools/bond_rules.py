"""A player-executed Alpha I Bond prototype using the existing slot-5 entry point."""


def install_prototypes(fn, say, menu, button, put, test, guard, call, sid, functions, families, playable):
    assert 'Pidgey' in playable
    pidgey = str(sid(families['pidgey'], 'Pidgey'))
    # The generic slot enforces level >= 2, an active pact, bond >= 10%, and cooldown.
    functions['special/' + pidgey] = [call('bond/quick_attack')]
    functions['show/' + pidgey][0] = menu(
        button('5 · Quick Attack', 45), 'Pidgey · hasta 3 bloques hacia la mirada · 8 s base')
    # Test center and standing footprint at every sample.
    points = (('~', '~'), ('~-.3', '~-.3'), ('~-.3', '~.3'), ('~.3', '~-.3'), ('~.3', '~.3'))
    floors = ('water','lava','powder_snow','fire','soul_fire','cactus','magma_block')
    # A denied sample terminates remaining movement without altering facing or the last valid destination.
    checks = [
        f'execute unless block {x} {y} {z} #origins:dash_air run return 0'
        for x, z in points for y in ('~', '~1')]
    checks += [f'execute if block ~ ~-1 ~ minecraft:{b} run return 0' for b in floors]
    fn('bond/dash_step',
       'execute unless loaded ~ ~ ~ run return 0',
       *checks,
       'execute if block ~ ~-1 ~ #origins:dash_air run return 0',
       'tp @s ~ ~ ~',
       put('ready', 1),
       'scoreboard players remove @s or.roll 1',
       'execute if score @s or.roll matches 1.. positioned ^ ^ ^0.25 run function origins:bond/dash_step')
    fn('bond/quick_attack',
       put('ready', 0), put('roll', 12),
       'execute at @s rotated ~ 0 positioned ^ ^ ^0.25 run function origins:bond/dash_step',
       guard('score @s or.ready matches 1','Quick Attack necesita suelo transitable delante.'),
       put('cd5',160), put('roll',3),
       'execute at @s anchored eyes positioned ^ ^ ^0.5 anchored feet run function origins:ray',
       'execute at @s run tag @e[tag=or.primary,distance=..3,sort=nearest,limit=1] add or.target',
       put('hp',4),
       'execute at @s if entity @e[tag=or.target,distance=..3] run function origins:damage',
       call('build/cd5'),say('Pidgey · Quick Attack','aqua'))
