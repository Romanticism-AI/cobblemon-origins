"""Copy the pinned creative archive to a new dedicated Fabric client run directory."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import shutil
from zipfile import ZipFile

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_UNPACKED = 128 * 1024 * 1024
SCOPE = 'ORIGINS - Terrain Review/'
WORLD = 'ORIGINS-Visual-QA'


def stage(archive, run, revision, expected):
    if not re.fullmatch('[a-f0-9]{40}', revision) or not re.fullmatch('[a-f0-9]{64}', expected):
        raise ValueError('Expected an exact source revision and trusted archive digest')
    if not archive.is_file() or archive.is_symlink() or not 0 < archive.stat().st_size <= MAX_ARCHIVE:
        raise ValueError('Not a bounded source archive')
    raw = archive.read_bytes()
    if len(raw) > MAX_ARCHIVE or sha256(raw).hexdigest() != expected:
        raise ValueError('Original creative ZIP does not match the trusted digest')
    with ZipFile(BytesIO(raw)) as zipf:
        rows = zipf.infolist()
        names = [p.filename for p in rows]
        if len(names) != len(set(names)) or sum(x.file_size for x in rows) > MAX_UNPACKED:
            raise ValueError('Duplicate or oversized archive members')
        selected = []
        for info in rows:
            name = info.filename
            if name in {'LEEME.txt', 'RECORRIDO.txt'}:
                continue
            nested = name[len(SCOPE):]
            if not name.startswith(SCOPE) or not re.fullmatch(r'(?:level\.dat|region/r\.-?[0-9]+\.-?[0-9]+\.mca)', nested):
                raise ValueError(f'Unexpected inspected save entry: {name!r}')
            selected.append((info, nested))
        if not any(n == 'level.dat' for _, n in selected) or not any(n.startswith('region/') for _, n in selected):
            raise ValueError('Missing native metadata or terrain regions')
        # Refuse all existing client directories: never edit a user's run/saves.
        run.mkdir(mode=0o700)
        world = run / 'saves' / WORLD
        (world/'region').mkdir(parents=True)
        for info, nested in selected:
            with zipf.open(info) as src, (world/nested).open('xb') as dst:
                shutil.copyfileobj(src, dst)
    with (run/'origins-visual-source.properties').open('x', encoding='ascii') as receipt:
        receipt.write(f'revision={revision}\nterrainArchiveSha256={expected}\n')
    return world


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--creative-archive', type=Path, required=True)
    p.add_argument('--run-dir', type=Path, required=True)
    p.add_argument('--revision', required=True)
    p.add_argument('--terrain-sha256', required=True)
    a = p.parse_args()
    print(stage(a.creative_archive, a.run_dir, a.revision, a.terrain_sha256))
