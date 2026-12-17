"""Optional exact-source repair recipes, off by default."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from sparse_harvest_runtime import PROFILE, audited, pos

NS = 'origins_sparse_service'
S = 'owxf_service'
G = 'owxf_gate'
P = 'owxf_paid'
SERVICE = {'zapdos': ('Clay Grip Bedding', 'shears'),
           'moltres': ('Calcite Collar Dressing', 'wooden_pickaxe')}


def build(rows=()):
    f = {}

    def put(key, *commands):
        f[key] = '\n'.join(commands) + '\n'

    def say(line):
        return 'tellraw @s ' + json.dumps({'text': line})

    def need(condition, line):
        return f'execute unless {condition} run return run ' + say(line)

    put('load', f'scoreboard objectives add {S} trigger',
        f'scoreboard objectives add {G} dummy', f'scoreboard objectives add {P} dummy',
        *(f'scoreboard players add #{realm} {G} 0' for realm in SERVICE))
    if not rows:
        put('tick', 'return 0')
        return f
    tick = []
    for row in rows:
        if row['stage'] != 'off_private_sparse_proof' or any(row['switches'].values()):
            raise ValueError('Expected an inactive audited binding')
        realm = row['realm']
        p = PROFILE[realm]
        r, t = p['realm'], p['tier']
        name, base = SERVICE[realm]
        wear = f'owrh_uses{r}'
        x, y, z = row['stand_feet']
        bx, by, bz = row['host']
        gate = (f'if score #build owz_state matches 2 if score #{row["job_id"]} owzs_stage matches 2 '
                f'if score #{realm} owxg_gate matches 1 if score #{realm} {G} matches 1')
        if r == 2:
            gate += ' if score #zapdos owsr_gate matches 1'
        face = (f'if loaded ~ ~ ~ if block {pos(row["host"])} {row["host_block"]} '
                f'if block {bx} {by+1} {bz} minecraft:air '
                f'if block {x} {y-1} {z} {row["standing_support"]} '
                f'if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air')
        player = (f'@a[distance=..0.79,gamemode=adventure,tag=owrh.issued{r},tag=owxg.qual{r},'
                  f'scores={{owz_realm={r},owzc_level={p["level"]}..,owxg_rank={t}..}}]')
        tick.append(f'execute in minecraft:overworld positioned {x+.5} {y} {z+.5} {gate} {face} '
                    f'as {player} if dimension minecraft:overworld run function {NS}:face/{realm}')
        put(f'face/{realm}', f'scoreboard players enable @s {S}',
            *(f'execute if score @s {S} matches {q} run function {NS}:repair/{realm}/{q}' for q in (1,2,3)),
            f'execute if score @s {S} matches 9 run ' + say(
                f'{name}: hold your issued tool; /trigger {S} set 1, 2 or 3 selects material quality for +2, +3 or +4 uses.'))
        tool = f'minecraft:{base}[custom_data~{{origins_realm_harvest:{{realm:{r},tier:1,tool:1b}}}}]'
        for q, gain in enumerate((2, 3, 4), 1):
            mat = (f'minecraft:{p["item"]}[custom_model_data={p["model"]},custom_data~{{origins_sparse:'
                   f'{{source:"{row["id"]}",realm:{r},tier:{t},quality:{q}}}}}]')
            put(f'repair/{realm}/{q}',
                need(f'items entity @s weapon.mainhand {tool}', 'Hold the matching issued tool.'),
                need(f'score @s {wear} matches 0..{12-gain}', f'At least {gain} uses must be worn.'),
                f'scoreboard players set @s {P} 0',
                f'execute store result score @s {P} run clear @s {mat} 1',
                need(f'score @s {P} matches 1', f'Bring one {row["label"]} Q{q}.'),
                f'scoreboard players add @s {wear} {gain}',
                say(f'{name}: restored {gain} uses.'))
    put('tick', *tick, *(f'scoreboard players set @a[scores={{{S}={test}}}] {S} 0'
                          for test in ('..-1', '1..')))
    return f


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output', type=Path)
    ap.add_argument('--proof-folder', type=Path)
    args = ap.parse_args()
    rows = audited(args.proof_folder) if args.proof_folder else []
    with ZipFile(args.output, 'w') as zip:
        def write(path, data):
            zip.writestr(ZipInfo(path, (2026, 1, 1, 0, 0, 0)), data, ZIP_DEFLATED, compresslevel=9)
        write('pack.mcmeta', json.dumps({'pack': {'pack_format': 48, 'description': 'ORIGINS optional sparse service (off)'}}))
        for tag in ('load','tick'):
            write(f'data/minecraft/tags/function/{tag}.json', json.dumps({'values':[f'{NS}:{tag}']}))
        for key, commands in sorted(build(rows).items()):
            write(f'data/{NS}/function/{key}.mcfunction', commands)
        if rows:
            write('origins-sparse-service-evidence.json', json.dumps(rows, sort_keys=True))


if __name__ == '__main__':
    main()
