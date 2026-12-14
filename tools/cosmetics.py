"""Stable identity shared by the dedicated server and the 1.21.1 resource pack."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
NS = 'origins_rpg'
ARMOR = {'boots','robe','cloak','chestplate','gauntlets'}


def rows(table):
    with (ROOT/'content'/(table+'.tsv')).open(encoding='utf8') as source:
        return list(csv.DictReader(source, delimiter='\t'))


def designs():
    catalog = {r['family']: r for r in rows('art')}
    ids = set()
    for entry in rows('equipment'):
        a = catalog[entry['family']]
        stage = int(entry['stage'])
        model = 421000 + 10*int(a['series']) + stage
        assert model not in ids and 421000 < model < 422000
        ids.add(model)
        yield dict(entry, **{k:v for k,v in a.items() if k!='family'}, model=model,
                   base=a['colors'].split(',')[stage-1])


def bundle(jar):
    lines = ['design\tmodel\tdye']
    for d in designs():
        lines.append(f"{d['id']}\t{d['model']}\t{d['base']}")
        if d['kind'] in ARMOR:
            # A non-template item avoids shadowing a vanilla smithing recipe.
            pattern = dict(asset_id=NS+':'+d['id'],decal=False,description={'text':d['name']},
                           template_item='minecraft:barrier')
            jar.writestr(f"data/{NS}/trim_pattern/{d['id']}.json",json.dumps(pattern))
    jar.writestr('origins/models.tsv','\n'.join(lines)+'\n')
