"""Compile exact OFF guardian ancestry and milestone preconditions; no runtime authority."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wildlife'))
from canonical_drop_tables import compile_tables, _unique
from verify_cobblemon_drop_abi import PIN

MILESTONES = 'c3e34b1998a240c10678b541c9b17ee4c5f73a14936c2f19f066ef10e20dc3ce'
SEEDS = {
    'articuno': ['moraine', 'iceglass', 'whiteout'],
    'zapdos': ['reedglass', 'fulgar', 'thunderhead'],
    'moltres': ['cinderline', 'blackglass', 'ashencrown'],
}
NATIVE_PATH = re.compile(r'data/cobblemon/species/generation[0-9]+/([a-z][a-z0-9_]*)\.json')
NATIVE_SPECIES = re.compile(r'(?:cobblemon:)?([a-z][a-z0-9_]*)')
PRIOR = 'proposed_quest_unlock_only_after_native_level_and_clear_proof'


def native_index(jar):
    with jar.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != PIN:
            raise ValueError('unreviewed native jar')
    with zipfile.ZipFile(jar) as archive:
        index = {}
        for name in archive.namelist():
            if not (match := NATIVE_PATH.fullmatch(name)):
                continue
            species = match[1]
            if species in index:
                raise ValueError(f'ambiguous default species entry: {species}')
            index[species] = name
    return index


def ancestry(root, target, load):
    """Find a positive default-form path without interpreting conditional/form modifiers."""
    queue, seen = [[root]], set()
    while queue:
        path = queue.pop(0)
        species = path[-1]
        if species in seen:
            continue
        seen.add(species)
        data = load(species)
        if not data or data.get('implemented') is not True:
            continue
        if species == target:
            return path
        for evolution in data.get('evolutions', []):
            if match := NATIVE_SPECIES.fullmatch(evolution['result']):
                if match[1] not in seen:
                    queue.append([*path, match[1]])
    raise ValueError(f'no default native ancestry: {root} -> {target}')


def compile_rows(data, roots, load):
    if data.get('schema') != 'origins/encounters/1' or data.get('activation') is not False:
        raise ValueError('only the OFF authored schema is allowed')
    dungeons = data['dungeons']
    by_id = {row['id']: row for row in dungeons}
    if len(dungeons) != 9 or set(by_id) != {key for chain in SEEDS.values() for key in chain}:
        raise ValueError('expected exactly the nine authored dungeons')
    output = []
    for realm, chain in SEEDS.items():
        for index, key in enumerate(chain):
            row = by_id[key]
            seed, admission = row['guardian'], row['admission']
            level, previous = (3, 6, 10)[index], chain[index - 1] if index else None
            if (row['realm'] != realm or row['level'] != level or row['egg'] is not (level == 10)
                    or row['activation'] is not False or row['rewardPolicy'] is not None
                    or seed['status'] != 'proposed' or admission['minimumLevel'] != level
                    or admission['power'] != 'verified_character_level' or admission['scope'] != 'frozen_roster'
                    or admission['partyMinimum'] != (2 if level == 10 else 1)
                    or admission['previousMilestone'] != previous
                    or admission['previousMilestonePolicy'] != (PRIOR if previous else 'not_required')):
                raise ValueError(f'{key}: unsupported progression or activation')
            root = roots.get(seed['family'])
            if not root or realm.title() not in root.realms or not re.fullmatch(r'[A-Z][a-z]+', seed['species']):
                raise ValueError(f'{key}: seed root, realm, or species is invalid')
            species = seed['species'].lower()
            path = ancestry(root.native_id.split(':', 1)[1], species, load)
            if seed['wild_only'] is not (len(path) > 1):
                raise ValueError(f'{key}: evolved flag disagrees with native ancestry')
            output.append({'dungeon': key, 'realm': realm, 'level': level, 'family': root.family,
                           'species': f'cobblemon:{species}', 'form': 'standard',
                           'ancestry': [f'cobblemon:{name}' for name in path],
                           'requiredPriorNativeClear': previous, 'partyMinimum': admission['partyMinimum'],
                           'eggRitualSeparate': row['egg'], 'status': 'proposed', 'rewardPolicy': None})
    return output


def compile_contract(catalog, jar, milestones):
    raw = milestones.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MILESTONES:
        raise ValueError('unreviewed authored milestones')
    data = json.loads(raw, object_pairs_hook=_unique)
    catalog_bytes = catalog.read_bytes()
    stage_ii = compile_tables(catalog_bytes)
    index = native_index(jar)
    with zipfile.ZipFile(jar) as archive:
        def load(species):
            if name := index.get(species):
                return json.loads(archive.read(name), object_pairs_hook=_unique)
            return None
        rows = compile_rows(data, {root.family: root for root in stage_ii.values()}, load)
    return {'schema': 'origins/native-guardian-proposal/1', 'activation': False,
            'sources': {'milestones': MILESTONES, 'cobblemon': PIN,
                        'stageII': hashlib.sha256(catalog_bytes).hexdigest()}, 'rows': rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog', type=Path)
    parser.add_argument('jar', type=Path)
    parser.add_argument('--milestones', type=Path, default=Path(__file__).with_name('milestones.json'))
    args = parser.parse_args()
    print(json.dumps(compile_contract(args.catalog, args.jar, args.milestones), indent=2, sort_keys=True))
