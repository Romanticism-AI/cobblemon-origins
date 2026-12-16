"""Additive Pidgey commission; deliberately does not change the legacy loot table."""
from commissions import gear_stack
from economy import SHOP, ask, take
from server import button, call, fn, functions, guard, menu, put, say, test
from trades import JOBS, SPEC, describe

MODEL = 423202
CATALOG_TRIGGER = 351
CRAFT_TRIGGER = 352
WORK = 'windfeather_bow'
TAG = 'or.pattern_' + WORK
MIN_LEVEL = 2
OFFICE = 'Carpentry'
PRACTICE = f'or.j{JOBS.index(OFFICE)}'
# Resolve by canonical species to respect the world branch's stable material IDs.
MAT = {d['s']: n for n, d in SPEC.items()}
COST = {MAT['Pidgey']: 4, MAT['Pidgeotto']: 1, 4110: 2, 4120: 1}
GEAR_RECORD = dict(id=WORK, name='Windfeather Bow', n=MAT['Pidgey'], grade=1,
                   cat='weapon', base='bow', model=MODEL, species='Pidgey',
                   profession=OFFICE,
                   perk='Arco base de Minecraft. Wind Barrage aún no está activa.')

def register():
    """Register deliberately additive UI routes and the single-invocation craft."""
    functions['cards'].append(menu(button('Windfeather Bow · Piloto', CATALOG_TRIGGER)))
    for species in ('pidgey', 'pidgeotto'):
        study = functions[f'study/{species}']
        ix = next(i for i, line in enumerate(study) if 'or.study ' in line)
        study[ix + 2:ix + 2] = [
            'execute unless entity @s[tag=' + TAG + '] run ' +
            say('Diseño aprendido · Windfeather Bow', 'green'),
            'tag @s add ' + TAG,
        ]
    fn('pilot/catalog/' + WORK,
       say('Windfeather Bow · Pidgey · Nivel 2'),
       say('Piloto de Carpentry · ' + describe(COST), 'aqua'),
       say('Dawn Quill (Pidgey) y Crest Pennant (Pidgeotto) son sustitutos de prueba.'),
       say('El arco usa munición y ataque de Minecraft. Wind Barrage aún no está activa.', 'gray'),
       'execute unless entity @s[tag=' + TAG + '] run ' + say('Estudia a Pidgey o Pidgeotto.', 'red'),
       menu(button('Fabricar', CRAFT_TRIGGER), button('Catálogo', 97)))
    # A non-stackable bow must go to an empty player-storage slot. Refuse full inventory
    # instead of allowing /give to spill crafting output onto the ground.
    free_slot = [
        f'execute unless items entity @s {slot} * run ' + put('ready', 1)
        for slot in [*(f'hotbar.{i}' for i in range(9)), *(f'inventory.{i}' for i in range(27))]
    ]
    fn('pilot/craft/' + WORK, SHOP,
       guard('entity @s[tag=' + TAG + ']', 'Estudia primero a Pidgey o Pidgeotto.'),
       guard(f'score @s or.lv matches {MIN_LEVEL}..', 'Requiere nivel 2.'),
       *ask(COST), put('ready', 0), *free_slot,
       guard('score @s or.ready matches 1', 'Deja un espacio libre en tu inventario.'),
       'execute store success score @s or.ready run give @s ' + gear_stack(GEAR_RECORD) + ' 1',
       guard('score @s or.ready matches 1', 'No se pudo entregar el arco.'),
       *take(COST), f'scoreboard players add @s {PRACTICE} 1',
       say('Windfeather Bow · +1 práctica de Carpentry', 'green'))
    functions['menu'].extend([
        test('temp', CATALOG_TRIGGER, call('pilot/catalog/' + WORK)),
        test('temp', CRAFT_TRIGGER, call('pilot/craft/' + WORK)),
    ])
