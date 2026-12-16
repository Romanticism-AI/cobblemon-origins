#!/usr/bin/env python3
"""Check the generated ORIGINS datapack. No dependency besides Python."""
import argparse
import csv
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
FUNC = 'data/origins/function/'
ROOT_REPAIRS = {'igglybuff', 'cleffa', 'pichu', 'happiny'}
STALE_EVOLUTION = re.compile(r'scoreboard players set @s or\.mate (?!0\b)\d+')
BOSS_LEVELS = (3, 6, 10)

def run(pack, source, require_area=False, require_pidgey=False, models=None,
        deferred_roster=False, require_pidgey_action=False):
    failures = []
    def expect(check, label):
        if not check:
            failures.append(label)
    with ZipFile(pack) as archive:
        names = sorted(archive.namelist())
        commands = {n[len(FUNC):-len('.mcfunction')]: archive.read(n).decode('utf-8')
                    for n in names if n.startswith(FUNC) and n.endswith('.mcfunction')}
        for tag in ('load', 'tick'):
            links = json.loads(archive.read(f'data/minecraft/tags/function/{tag}.json'))
            expect('origins:' + tag in links['values'] and tag in commands, f'Missing {tag} hook')
    def get(path):
        return commands.get(path, '')
    tick, menu, guide = map(get, ('tick', 'menu', 'guide'))
    expect('scoreboard players enable @a origins' in tick, 'Player entry: /trigger origins not enabled')
    expect('origins:menu' in tick and 'or.temp = @s origins' in menu, 'Player entry: /trigger origins not routed')
    expect(bool(re.search(r'or\.temp matches 1 .*origins:guide', menu)), 'Guide route for /trigger origins lost')
    for n in (2, 3):
        expect(bool(re.search(r'or\.temp matches ' + str(n) + r' .*origins:observe', menu)),
               f'Player entry: /trigger origins set {n} not routed to observation')
    expect('origins:challenge' in menu, 'Boss challenge no longer routed from menu')
    expect(not re.search(r'(Evolucionar v.nculo|/trigger origins set 73)', guide, re.I),
           'Player guide still advertises evolution')
    def can_mutate(key, seen=None):
        seen = set() if seen is None else seen
        if key in seen:
            return False
        seen.add(key)
        body = get(key)
        return bool(STALE_EVOLUTION.search(body)
                    or re.search(r'^\$.*function origins:next/', body, re.M)
                    or any(can_mutate(target, seen) for target in re.findall(r'function origins:([\w/-]+)', body)))
    expect(not any(can_mutate(key) for key in commands if key.startswith('next/')),
           'Evolution-stage mutation handlers still compiled')
    for line in menu.splitlines():
        if re.search(r'or\.temp matches 73\b', line):
            targets = re.findall(r'function origins:([\w/-]+)', line)
            expect(not any(can_mutate(key) for key in targets), 'Trigger 73 still routes to an evolution mutator')
    for realm in ('articuno', 'zapdos', 'moltres'):
        prefix = f'rite/{realm}/'
        paths = sorted(k for k in commands if k.startswith(prefix))
        roles = ('warrior','rogue','hunter','mage','priest','guardian')
        if not deferred_roster:
            expect(len(paths) == 6 and prefix+'guardian' in paths, f'{realm} does not offer six classes')
        for number, role in enumerate(roles, 1):
            if deferred_roster and number == 6 and prefix+role not in paths:
                continue
            cmd = get(prefix + role)
            expect(bool(re.search(rf'scoreboard players set @s or\.class {number}\b', cmd)),
                   f'Class {role} in {realm} does not use compatible ID {number}')
            expect('scoreboard players set @s or.lv 1' in cmd, f'Rite {realm}/{role} does not start at Lv 1')
    progress = get('progress')
    levels = re.findall(r'or\.xp matches (\d+) run scoreboard players set @s or\.lv (\d+)', progress)
    expect(levels == list(zip(map(str, (1,3,6,10,15,21,28,36,45)), map(str, range(2,11)))),
           f'XP flow changed from the documented nine thresholds: {levels}')
    for i in range(9):
        realm, tier = divmod(i, 3)
        cmd = get(f'boss/start{i}')
        for guard in (f'or.realm matches {realm+1}', f'or.lv matches {BOSS_LEVELS[tier]}..',
                      f'or.wins matches {tier}..', f'tag=or.res{i}_0,tag=or.res{i}_1'):
            expect(guard in cmd, f'Boss {i+1} missing gate {guard}')
        expect(f'tag=!or.res{i}_1,tag=or.res{i}_0' in tick, f'Boss {i+1} second resonator lacks first gate')
        expect('origins:progress' in get(f'boss/reward{i}'), f'Boss {i+1} reward no longer offers progression')
    observed = {key.split('/',1)[1] for key, cmd in commands.items() if key.startswith('study/')
                and (STALE_EVOLUTION.search(cmd) or
                     any(STALE_EVOLUTION.search(get(ref)) for ref in re.findall(r'function origins:([\w/-]+)',cmd)))}
    # Check reportable handler coverage. A missing habitat marker cannot be proved by a zip alone.
    missing_roots = sorted(x for x in ROOT_REPAIRS if not get('study/'+x))
    if deferred_roster:
        print('DEFERRED ROSTER: missing root handlers:', ', '.join(missing_roots) or 'none')
        print('DEFERRED ROSTER: Guardian is optional in this test mode')
    else:
        expect(not missing_roots, 'Missing study handlers for new roots: ' + ', '.join(missing_roots))
    forbidden_aliases = {'jigglypuff','clefairy','pikachu','chansey','wartortle','blastoise','pidgeotto'}
    expect(not observed & forbidden_aliases, 'Evolved study handlers can pact: ' + ', '.join(sorted(observed & forbidden_aliases)))
    if source and observed:
        with (source/'content/families.tsv').open(encoding='utf-8') as file:
            canonical = {row['stages'].split(',')[0].lower() for row in csv.DictReader(file, delimiter='\t')}
        expect(not observed - canonical, 'Non-root handlers can pact: ' + ', '.join(sorted(observed-canonical)))
    if require_pidgey_action:
        with (source/'content/art.tsv').open(encoding='utf-8') as file:
            pidgey = next(int(row['series']) * 10 + 1 for row in csv.DictReader(file, delimiter='\t')
                          if row['family'] == 'pidgey')
        expect('pidgey' in observed, 'Pidgey root study is not pact-capable')
        expect('or.temp matches 41..45 run function origins:cast' in menu and
               'or.temp matches 45 run function origins:slot/5' in get('cast'),
               'Player action /trigger origins set 45 is not routed to slot 5')
        slot5 = get('slot/5')
        expect('or.cd5 matches 0' in slot5 and 'origins:special' in slot5, 'Slot 5 lost cooldown or species dispatch')
        expect('Quick Attack' in get(f'show/{pidgey}') and 'origins:bond/quick_attack' in get(f'special/{pidgey}'),
               'Pidgey Quick Attack not advertised and routed')
        dash, action = get('bond/dash_step'), get('bond/quick_attack')
        expect('unless loaded' in dash and '#origins:dash_air' in dash and '0.25' in dash and
               'or.roll 12' in action and 'or.cd5 160' in action,
               'Pidgey Quick Attack lost loaded space / sweep / three-block / 8s base checks')
        expect(tick.find('origins:bond/migrate') < tick.find('origins:menu') and 'origins:bond/migrate' in tick,
               'Old stale bonds may trigger before migration')
        expect(not re.search(r'scoreboard players set @s or\.(?:lv|study|realm|class|xp)\b', get('bond/retire')),
               'Migration changes a non-bond profile field')
    if require_pidgey:
        expect('origins:builditem/windfeather_bow' in menu, 'Windfeather Bow is not reachable from player menu')
        item = get('builditem/windfeather_bow')
        expect(bool(re.search(r'give @s minecraft:bow\[[^\n]*custom_model_data=423202\b',item)),
               'Windfeather Bow craft result disagrees with 423202 bow contract')
        expect('or.pattern_windfeather_bow' in get('study/pidgey') and 'or.pattern_windfeather_bow' in item,
               'Pidgey research does not open the Windfeather Bow crafting pattern')
        expect(not any(re.search(r'wind barrage', cmd, re.I) for cmd in commands.values()),
               'Datapack advertises Wind Barrage before implementation')
        if models:
            with ZipFile(models) as archive:
                overrides = json.loads(archive.read('assets/minecraft/models/item/bow.json')).get('overrides', [])
                refs = [v['model'] for v in overrides if v.get('predicate', {}).get('custom_model_data') == 423202]
                expect(bool(refs),'Windfeather Bow has no resourcepack override for 423202')
                for ref in refs:
                    namespace, model = ref.split(':',1)
                    expect(f'assets/{namespace}/models/{model}.json' in archive.namelist(),
                           f'Windfeather Bow model override points to missing {ref}')
    caps = [(key, line) for key, cmd in commands.items() for line in cmd.splitlines()
            if re.search(r'limit=[2-9]\b', line) and 'add or.target' in line]
    for key, line in caps[:8]:
        print('AOE CAP:', key, line)
    if require_area:
        expect(not caps, f'{len(caps)} combat AoE target cap selector(s) remain')
    print(f'Checks over {len(commands)} generated functions. Detectable direct/one-hop pact routes: {len(observed)}.')
    print(f'Uncapped AoE target selection: {"not verified" if not caps else f"{len(caps)} cap selectors detected"}.')
    for msg in failures:
        print('FAIL:', msg)
    return int(bool(failures))

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pack', type=Path, default=ROOT/'build'/'ORIGINS-Data.zip')
    parser.add_argument('--source', type=Path, default=ROOT, help='Checkout corresponding to the zip')
    parser.add_argument('--require-uncapped-area', action='store_true',
                        help='Fail when legacy target caps remain; full Stage II acceptance only.')
    parser.add_argument('--require-pidgey-kit', action='store_true', help='Check Windfeather Bow release contract')
    parser.add_argument('--models', type=Path, help='Optional matching resource-pack ZIP')
    parser.add_argument('--require-pidgey-action', action='store_true', help='Check the Pidgey Quick Attack prototype')
    parser.add_argument('--allow-deferred-roster', action='store_true',
                        help='First root-eligibility slice only: Guardian and four new roots may be absent')
    args=parser.parse_args()
    raise SystemExit(run(args.pack, args.source, args.require_uncapped_area, args.require_pidgey_kit, args.models,
                         args.allow_deferred_roster, args.require_pidgey_action))
