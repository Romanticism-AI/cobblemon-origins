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
    return kind if kind in ('charm','shield') else 'weapon'


def designs():
    catalog = {r['family']: r for r in rows('art')}
    weapons = dict(Warrior='short_spear', Rogue='dagger', Hunter='bow', Mage='wand', Priest='staff')
    armor = dict(Warrior='chestplate', Rogue='cloak', Hunter='cloak', Mage='robe', Priest='robe')
    names = dict(short_spear='Lanza', dagger='Daga', bow='Arco', wand='Varita', staff='Báculo',
                 chestplate='Coraza', cloak='Capa', robe='Túnica', charm='Talismán')
    ids = set()
    for entry in rows('equipment'):
        a = catalog[entry['family']]
        stage = int(entry['stage'])
        model = 421000 + 10*int(a['series']) + stage
        piece=dict(entry, **{k:v for k,v in a.items() if k!='family'}, model=model,
                   base=a['colors'].split(',')[stage-1])
        group = [piece]
        for category,kind,delta,job in [
                ('weapon',weapons[entry['role']],1000,'Armería'),
                ('armor',armor[entry['role']],2000,'Sastrería' if entry['role']!='Warrior' else 'Armería'),
                ('charm','charm',5,'Orfebrería')]:
            if slot(entry['kind'])==category: continue
            prefix = category+'_'
            group.append(dict(piece, kind=kind, id=prefix+entry['id'], model=model+delta,
                       previous='-' if entry['previous']=='-' else prefix+entry['previous'],
                       name=names[kind]+' de '+entry['species'], profession=job, extra=True))
        for d in group:
            assert d['model'] not in ids and 421000 < d['model'] < 424000
            ids.add(d['model'])
            yield d


def trims(pack):
    for d in designs():
        if d['kind'] in ARMOR:
            pattern = dict(asset_id=NS+':'+d['id'], decal=False, description={'text':d['name']},
                           template_item='minecraft:barrier')
            pack.writestr(f"data/{NS}/trim_pattern/{d['id']}.json",json.dumps(pattern))
