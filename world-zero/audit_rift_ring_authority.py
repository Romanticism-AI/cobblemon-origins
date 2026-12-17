"""Audit the private packaged F007 authorization surface. Does not run a player."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from canonical_rift_ring import BOND, ITEM, N, build

PREFIX = f'data/{N}/function/'
FORBIDDEN = re.compile(r'(?<![\w:.])(?:give\s|loot\s|item (?:modify|replace)\s|'
                       r'tag\s+[^\n]+\s+add\s|summon\s|effect give\s|advancement grant\s)')


def require(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def inspect_functions(members):
    def get(f):
        return members[f'{PREFIX}{f}.mcfunction']
    all_functions = {p[len(PREFIX):-len('.mcfunction')]: text for p, text in members.items()
                     if p.startswith(PREFIX) and p.endswith('.mcfunction')}
    scope, request, api = (get(f) for f in ('scope', 'request', 'interface'))
    need_scope = f'execute unless function {N}:scope run return 0'
    grant = f'execute if function {N}:scope run scoreboard players enable @s owrg_blink'
    for prerequisite in (f'tag={BOND}', 'owzp_class=4', 'owzp_lv=2..10', 'owz_realm=1',
                         'owpa_home=1', 'owz_entry_safe=..0', 'gamemode=adventure',
                         'OnGround:1b', 'DeathTime:0s', 'function origins_canonical_arrival:pad/articuno',
                         'items entity @s weapon.offhand ' + ITEM):
        require(prerequisite in scope, 'Missing scope prerequisite: ' + prerequisite)
    require('scoreboard players set #armed owrg_gate 0' in get('load'),
            'Ring must be off on reload')
    require('scoreboard players reset * owrg_blink' in get('operator/disarm'),
            'Disarm must clear queued input')
    require(api.splitlines()[-1] == grant, 'Trigger enable must be the last scoped interface operation')
    require(request.splitlines()[:2] == ['scoreboard players set @s owrg_blink 0', need_scope],
            'Each submitted request must consume input then recheck authority before any effects')
    move = 'run teleport @s'
    cooldown = 'scoreboard players set @s owrg_cd 500'
    require(request.index(need_scope)<request.index(':path')<request.index(move)<request.index(cooldown),
            'Geometry, repositioning and cooldown are not ordered under authority')
    for path, text in all_functions.items():
        require(not FORBIDDEN.search(text), f'Unexpected item/authority/side-effect writer in {path}')
        require((move in text) == (path == 'request'), 'Unexpected teleport path')
        require(('players enable @s owrg_blink' in text) == (path == 'interface'),
                'Unexpected trigger enable path')
        if path == 'profile/requirements':
            reads = [line for line in text.splitlines() if BOND in line]
            require(len(reads) == 1 and reads[0].startswith(
                f'execute unless entity @s[tag={BOND}] run tellraw @s '),
                'Profile may only read native authority for its private gap explanation')
            require('scoreboard players' not in text and 'clickEvent' not in text,
                    'Profile may not mutate state or present an action')
        else:
            require((BOND in text) == (path == 'scope'), 'Unexpected native authority reference/writer')
        require((cooldown in text) == (path == 'request'), 'Unexpected Blink cooldown writer')


def audit(catalog, packaged):
    canonical = build(catalog)
    with ZipFile(packaged) as z:
        records = z.infolist()
        require(len(records) == len(canonical) and {r.filename for r in records} == set(canonical),
                'Unexpected missing, duplicate, or extra pack members')
        require(all(r.file_size <= 65536 for r in records), 'Overlarge pack member')
        contents = {r.filename: z.read(r).decode('utf-8') for r in records}
    inspect_functions(contents)
    require(contents == canonical, 'Pack differs from canonical Rift Ring compiler')
    return {'schema': 'origins/rift-ring-static-authorization/1',
            'pack_sha256': sha256(packaged.read_bytes()).hexdigest(),
            'exact_compiled_private_pack': True, 'trigger_and_recheck_guarded': True,
            'provider_supplied_by_pack': False, 'acquisition_or_ring_inventory_slots': False,
            'authenticated_player_tested': False, 'negative_gameplay_tested': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('catalog', type=Path)
    cli.add_argument('packaged', type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(audit(args.catalog, args.packaged), indent=2))
    except (ValueError, OSError, KeyError) as exc:
        cli.exit(1, f'REFUSED: {exc}\n')
