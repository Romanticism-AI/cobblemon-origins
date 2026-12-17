"""Build identical Stillwing preview content from its committed authorship sources."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from export_minecraft import export

ROOT = Path(__file__).resolve().parent
OUTER = 'ORIGINS-Stillwing-Sanctuary-Minecraft-1.21.1.zip'
INNER = 'ORIGINS-World-Zero-1.21.1.zip'
DOCS = ('INSTALAR.txt', 'server.properties.referencia.txt')
REPORT = 'world-zero-export.json'


def read_members(file):
    with ZipFile(file) as pack:
        paths = pack.namelist()
        if len(paths) != len(set(paths)):
            raise ValueError('Release contains duplicate entries')
        return {name: pack.read(name) for name in paths}


def verify(rebuilt, checked_in):
    actual, expected = read_members(rebuilt), read_members(checked_in)
    if set(actual) != set(expected):
        raise ValueError('Contents differ from checked-in release')
    for name in expected:
        if name == INNER:
            matches = read_members(BytesIO(actual[name])) == read_members(BytesIO(expected[name]))
        elif name == REPORT:
            matches = json.loads(actual[name]) == json.loads(expected[name])
        else:
            matches = actual[name] == expected[name]
        if not matches:
            raise ValueError(f'Release differs at {name}')


def build(outdir, *, architecture=ROOT / 'sanctuary_art.py', geometry_copy=None):
    outdir.mkdir(parents=True, exist_ok=True)
    release = outdir / OUTER
    with TemporaryDirectory(prefix='origins-preview-build-') as temp:
        scratch = Path(temp)
        geometry = scratch / 'Stillwing-Sanctuary.json'
        subprocess.run([
            sys.executable, str(ROOT / 'articuno/stillwing_terrain.py'),
            '--architecture', str(architecture), '--output', str(geometry),
        ], check=True)
        export(geometry, scratch)
        if geometry_copy is not None:
            geometry_copy.write_bytes(geometry.read_bytes())
        members = [(name, (ROOT / 'release' / name).read_bytes()) for name in DOCS]
        members += [(name, (scratch / name).read_bytes()) for name in (INNER, REPORT)]
    with ZipFile(release, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, payload in members:
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload, ZIP_DEFLATED, compresslevel=9)
    return release


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--verify-against', type=Path)
    args = parser.parse_args()
    if args.verify_against and (args.output_dir / OUTER).resolve() == args.verify_against.resolve():
        parser.error('Do not overwrite the reference ZIP used for comparison')
    path = build(args.output_dir)
    if args.verify_against:
        verify(path, args.verify_against)
        print('All release payloads match; compression bytes may vary by platform.')
    print(f'{sha256(path.read_bytes()).hexdigest()}  {path}')
