"""Assert production output exposes the pilot and delegates to existing loot rules."""
from zipfile import ZipFile

from cosmetics import BUILD
from trades import SPEC
from windfeather import CATALOG_TRIGGER, COST, CRAFT_TRIGGER, MIN_LEVEL, MODEL, PRACTICE, TAG, WORK
import json


def run():
    root = 'data/origins/function/'
    with ZipFile(BUILD/'ORIGINS-Data.zip') as pack:
        def function(path):
            return pack.read(root + path + '.mcfunction').decode()
        menu = function('menu')
        assert f'matches {CATALOG_TRIGGER} run function origins:pilot/catalog/{WORK}' in menu
        assert f'matches {CRAFT_TRIGGER} run function origins:pilot/craft/{WORK}' in menu
        assert '"value": "/trigger origins set ' + str(CATALOG_TRIGGER) + '"' in function('cards')
        assert '"value": "/trigger origins set ' + str(CRAFT_TRIGGER) + '"' in function('pilot/catalog/' + WORK)
        for species in ('Pidgey', 'Pidgeotto'):
            d = next(k for k, p in SPEC.items() if p['s'] == species)
            study = function('study/' + species.lower())
            assert 'tag @s add ' + TAG in study
            assert study.index('or.study ') < study.index('tag @s add ' + TAG)
            adv = json.loads(pack.read('data/origins/advancement/drop/' + str(d) + '.json'))
            assert adv['criteria']['win']['trigger'] == 'minecraft:player_killed_entity'
            drop = function('drop/' + str(d))
            assert 'or.roll matches ..65 run give @s' in drop and f'mat:{d},' in drop
        craft = function('pilot/craft/' + WORK)
        grant = craft.index('run give @s minecraft:bow[')
        assert f'work:"{WORK}"' in craft and f'custom_model_data={MODEL}' in craft
        assert f'or.lv matches {MIN_LEVEL}..' in craft[:grant] and f'tag={TAG}' in craft[:grant]
        assert 'tag=or.shop,distance=..9' in craft[:grant]
        assert all(f'unless items entity @s hotbar.{n} *' in craft[:grant] for n in range(9))
        assert all(f'unless items entity @s inventory.{n} *' in craft[:grant] for n in range(27))
        for n, qty in COST.items():
            ingredient = f'minecraft:echo_shard[custom_data~{{origins:{{mat:{n}}}}}]'
            assert f'clear @s {ingredient} 0' in craft[:grant]
            assert f'clear @s {ingredient} {qty}' in craft[grant:]
            assert craft[grant:].count(f'clear @s {ingredient}') == 1
        assert craft[grant:].index('unless score @s or.ready matches 1') < craft[grant:].index('clear @s')
        assert craft.index(f'scoreboard players add @s {PRACTICE} 1') > craft.rindex('clear @s')
    with ZipFile(BUILD/'ORIGINS-Models.zip') as models:
        bow = json.loads(models.read('assets/minecraft/models/item/bow.json'))
        for props in ({}, {'pulling': 1}, {'pulling': 1, 'pull': 0.75}, {'pulling': 1, 'pull': 1.0}):
            matching = [r['model'] for r in bow['overrides'] if all(dict(props, custom_model_data=MODEL).get(k, -1) >= q
                                                                 for k, q in r['predicate'].items())]
            assert matching and '/loom' not in matching[-1], matching
    print('PASS: live trigger route, study unlock, untouched loot odds, slot/quantity guards, bow delivery, cart debits, profession credit and vanilla model fallback')

if __name__ == '__main__':
    run()
