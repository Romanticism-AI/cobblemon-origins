"""Offline guide built from the same catalogues as the server, with no player data."""
import csv
from cosmetics import designs
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def rows(name):
    with (root/'content'/f'{name}.tsv').open(encoding='utf8') as source:
        return list(csv.DictReader(source, delimiter='\t'))


families = {row['id']: row for row in rows('families')}
roots = {row['species'] for row in rows('alpha_bond_roots')}
paths = {row['species']: row for row in rows('species') if row['species'] in roots}
gear=[]
pieces={d['species']:d for d in designs()}
drops={d['species']:d['name'] for d in rows('drops')}
for f in families.values():
    for i,s in enumerate(f['stages'].split(','),1):
        assert s not in paths or f['class']!='-'
        g=pieces.get(s)
        gear.append(dict(species=s,stage=i,family=f['id'],role=f['class'] if s in paths else 'Warrior',
                         name=drops[s],visual_direction=g['intent'] if g else '',kit=g))
assert len(gear)==len(drops)==227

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
print(f'Atlas: {len(gear)} species, {len(paths)} trees, {len(effects)} effects')
