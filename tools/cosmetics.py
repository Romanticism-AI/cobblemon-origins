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


def slot(kind):
    if kind in ARMOR: return 'armor'
    return kind if kind in ('shield','ring','pendant','relic') else 'weapon'

def designs():
    # Explicit commissions only. An evolutionary stage and a craft grade are independent.
    art={r['family']:r['series'] for r in rows('art')}
    parent={s:(f,i) for f in rows('families') for i,s in enumerate(f['stages'].split(','),1)}
    for index,d in enumerate(rows('equipment'),1):
        f,i=parent[d['species']]
        yield dict(d,stage=str(i),series=art[f['id']],family=f['id'],role=f['class'],realm=f['realms'].title(),
                   model=421800+index,command=300+index,grade=int(d['grade']))

def trims(pack):
    for d in designs():
        if d['kind'] in ARMOR:
            pattern = dict(asset_id=NS+':'+d['id'], decal=False, description={'text':d['name']},
                           template_item='minecraft:barrier')
            pack.writestr(f"data/{NS}/trim_pattern/{d['id']}.json",json.dumps(pattern))
