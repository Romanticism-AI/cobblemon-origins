"""Private practice-meter experiment, not an approved curve or tier unlock.

This derives three *replacement* harvest packs from an exact reviewed archive.
It never edits the original archive, authoring source, default bundle or saves.
"""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCE = '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
WORLD = 'ORIGINS-Private-Rehearsal/datapacks/'
CAP = 2147483647  # Scoreboard storage bound only; not an economy cap.
ADVENTURE_PLAYER = 'gamemode=adventure,type=minecraft:player'


@dataclass(frozen=True)
class Lane:
    label: str
    provider: str
    profession: str
    final: str
    receipt: str
    commit: tuple[str, ...]
    realm: int

    @property
    def filename(self):
        return 'ORIGINS-Canonical-' + self.label + '-OFF.zip'

    @property
    def gate(self):
        return f'owgp_g{self.realm}'

    @property
    def score(self):
        return f'owgp_x{self.realm}'

    @property
    def guard(self):
        return (f'execute if entity @s[{ADVENTURE_PLAYER},scores={{owz_realm={self.realm}}}] '
                f'if score #armed {self.gate} matches 1 '
                f'unless score @s {self.score} matches {CAP}.. '
                f'run scoreboard players add @s {self.score} 1')


LANES = (
    Lane('Frostpine', 'frostpine', 'Lumberjack', 'finish', 'owxft_paid',
         (' owxft_due ', 'function origins_canonical_frostpine:release/', 'function origins_canonical_frostpine:wear'), 1),
    Lane('Stormfern', 'stormfern', 'Herbalist', 'finish', 'owxsf_result',
         (' owxsf_ready ', 'function origins_canonical_stormfern:release/', 'function origins_canonical_stormfern:wear'), 2),
    Lane('Blackglass-Copper', 'blackglass', 'Miner', 'harvest', 'owxb_placed',
         ('scoreboard players remove @s owrh_uses3 ', ' owxb_due ', 'function origins_canonical_blackglass:release/',
          'function origins_canonical_blackglass:swing'), 3),
)


def fenced(archive):
    with ZipFile(BytesIO(archive)) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Ambiguous pack members')
        return {n: z.read(n) for n in names}


def replace(base, lane):
    src = fenced(base)
    ns = 'origins_canonical_' + lane.provider
    prefix = f'data/{ns}/function/'
    load = prefix + 'load.mcfunction'
    complete = [k for k in src if k.startswith(prefix + lane.final + '/') and k.endswith('.mcfunction')]
    if len(complete) != 3 or load not in src:
        raise ValueError('Expected exactly three authoritative success functions and one loader')
    data = src.copy()
    for key in complete:
        lines = src[key].decode().splitlines(keepends=True)
        # Fail closed if the current native economy loses any of its
        # material delivery success guard, debit, depletion or release.
        witness = f'execute unless score @s {lane.receipt} matches 1 run return run '
        denial = [i for i, line in enumerate(lines) if line.startswith(witness)]
        if len(denial) != 1 or not lines[-1].startswith('tellraw @s '):
            raise ValueError(f'Missing exact delivery rejection or final message: {key}')
        indexes = []
        for signal in lane.commit:
            indices = [i for i, line in enumerate(lines) if signal in line]
            if not indices or any(i <= denial[0] for i in indices):
                raise ValueError(f'Missing committed transaction witness: {signal}')
            indexes.extend(indices)
        if max(indexes) >= len(lines) - 1:
            raise ValueError('Expected committed mutation before completion announcement')
        lines.insert(len(lines)-1, lane.guard + '\n')
        data[key] = ''.join(lines).encode()
    data[load] += (f'scoreboard objectives add {lane.gate} dummy\n'
                   f'scoreboard objectives add {lane.score} dummy\n'
                   f'scoreboard players set #armed {lane.gate} 0\n').encode()
    for stage, body in {
        'arm': (f'execute unless score #armed owca_gate matches 1 run return 0\n'
                f'execute unless score #armed owpa_gate matches 1 run return 0\n'
                f'scoreboard players set #armed {lane.gate} 1\nreturn 1\n'),
        'disarm': f'scoreboard players set #armed {lane.gate} 0\nreturn 1\n',
    }.items():
        key = prefix + 'operator/practice_' + stage + '.mcfunction'
        if key in data:
            raise ValueError('Candidate operator function already exists')
        data[key] = body.encode()
    data['origins-gathering-practice-candidate.json'] = (json.dumps({
        'source_rehearsal_sha256': SOURCE, 'base_pack_sha256': sha256(base).hexdigest(),
        'profession': lane.profession, 'realm': lane.realm, 'scope': 'private measurement only',
        'on_load': 'OFF', 'count_per_completed_extraction': 1, 'affected_final_functions': sorted(complete),
        'tier_unlocks': False, 'rank_grants': False, 'class_xp': False, 'balance_approved': False,
    }, sort_keys=True) + '\n').encode()
    buf = BytesIO()
    with ZipFile(buf, 'w') as z:
        for key, value in sorted(data.items()):
            z.writestr(ZipInfo(key, (2026, 1, 1, 0, 0, 0)), value, ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def export(rehearsal: Path, output: Path):
    archive = rehearsal.read_bytes()
    if sha256(archive).hexdigest() != SOURCE:
        raise ValueError('Requires the exact reviewed hosted rehearsal; no mixed base or alias packs')
    source = fenced(archive)
    results = {lane.filename: replace(source[WORLD + lane.filename], lane) for lane in LANES}
    output.mkdir()
    for name, data in results.items():
        (output / name).write_bytes(data)
    return {k: sha256(v).hexdigest() for k, v in results.items()}


if __name__ == '__main__':
    from argparse import ArgumentParser
    p = ArgumentParser(description=__doc__)
    p.add_argument('rehearsal', type=Path)
    p.add_argument('output_directory', type=Path)
    a = p.parse_args()
    print(json.dumps(export(a.rehearsal, a.output_directory), sort_keys=True))
