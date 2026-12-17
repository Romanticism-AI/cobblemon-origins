"""Opt-in operator coordinator for the four canonical entry packs only."""
ENTRY_GATES=(
    ('origins_canonical_arrival','owca_gate'),
    ('origins_canonical_class','owpa_gate'),
    ('origins_canonical_tool_issue','owxt_gate'),
    ('origins_canonical_discovery','owdsc_gate'),
)
SCORE='owdsc_entry'

def emit(fn,ns):
    local=['execute unless dimension minecraft:overworld run return 0',
           'execute if entity @a run return 0']
    alloff=[f'execute unless score #armed {gate} matches 0 run return 0' for _,gate in ENTRY_GATES]
    active=[f'execute unless score #armed {gate} matches 1 run return 0' for _,gate in ENTRY_GATES]
    preload='function origins_canonical_arrival:operator/preload'
    pads=['archive/valid','pad/articuno','pad/zapdos','pad/moltres']
    checked=[f'execute unless function origins_canonical_arrival:{pad} run return 0' for pad in pads]
    stop=lambda pack:f'function {pack}:operator/disarm'
    fn('entry/prepare',*local,f'execute unless score #phase {SCORE} matches 0 run return 0',
       *alloff,f'execute unless {preload} run return 0',
       f'scoreboard players set #phase {SCORE} 1','return 1')
    fn('entry/verify',*local,*checked,'return 1')
    armed=[f'execute unless function {pack}:operator/arm run return run function {ns}:entry/rollback'
           for pack,_ in ENTRY_GATES]
    fn('entry/arm',*local,f'execute unless score #phase {SCORE} matches 1 run return 0',*alloff,
       f'execute unless function {ns}:entry/verify run return 0',*armed,
       f'scoreboard players set #phase {SCORE} 2','return 1')
    fn('entry/ready','execute unless dimension minecraft:overworld run return 0',
       f'execute unless score #phase {SCORE} matches 2 run return 0',*active,*checked,'return 1')
    fn('entry/rollback',*local,*(stop(pack) for pack,_ in reversed(ENTRY_GATES)),
       f'scoreboard players set #phase {SCORE} 0','return 0')
    fn('entry/stop',*local,
       f'execute if score #phase {SCORE} matches 1 run return run function {ns}:entry/release',
       f'execute unless score #phase {SCORE} matches 2 run return 0',
       *(stop(pack) for pack,_ in reversed(ENTRY_GATES)),
       f'scoreboard players set #phase {SCORE} 0','return 1')
    fn('entry/release',*local,f'execute unless score #phase {SCORE} matches 1 run return 0','function origins_canonical_arrival:ticket/release',
       f'scoreboard players set #phase {SCORE} 0','return 1')
    fn('entry/status',f'scoreboard players get #phase {SCORE}',
       *(f'scoreboard players get #armed {gate}' for _,gate in ENTRY_GATES),'return 1')
