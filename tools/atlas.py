"""Offline guide built from the same catalogues as the server, with no player data."""
import csv
from cosmetics import designs, slot
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def rows(name):
    with (root/'content'/f'{name}.tsv').open(encoding='utf8') as source:
        return list(csv.DictReader(source, delimiter='\t'))


families = {row['id']: row for row in rows('families')}
paths = {row['species']: row for row in rows('species')}
gear = rows('equipment')
pieces=list(designs())
for piece in gear:
    piece['kit']=[dict(name=d['name'],slot=slot(d['kind'])) for d in pieces if piece['species']==d['species']]
    species = piece['species']
    family = families[piece['family']]
    if (family['class'] != '-') != (species in paths):
        raise ValueError('Tree mismatch for '+species)

talents = (root/'src/main/java/origins/Talents.java').read_text(encoding='utf8')
effects = dict(re.findall(r'Map.entry\("([a-z]+)","([^"]+)"\)', talents))
if len(effects) != 19:
    raise ValueError('Review the effect descriptions')
template = (root/'tools/atlas.html').read_text(encoding='utf8')
data = json.dumps(dict(families=families, paths=paths, gear=gear, roles=rows('roles'), variants={v['skill']: v for v in rows('variants')},effects=effects),
                  ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
out = root/'build/ORIGINS-Atlas.html'
out.parent.mkdir(exist_ok=True)
out.write_text(template.replace('/*CATALOG*/',data), encoding='utf8')
print(f'Atlas: {len(gear)} designs, {len(paths)} trees, {len(effects)} effects')
