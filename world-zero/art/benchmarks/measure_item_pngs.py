"""Count PNG dimensions in one exact item-texture namespace of a local ZIP."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha1
import json
from pathlib import Path
import struct
from zipfile import ZipFile

PNG = b'\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR'


def dimensions(archive: ZipFile, name: str) -> tuple[int, int]:
    with archive.open(name) as member:
        header = member.read(24)
    if len(header) != 24 or not header.startswith(PNG):
        raise ValueError(f'invalid PNG header: {name}')
    width, height = struct.unpack('>II', header[16:])
    if not width or not height:
        raise ValueError(f'invalid PNG dimensions: {name}')
    return width, height


def measure(path: Path, prefix: str, expected: str) -> dict:
    # SHA-1 records the publisher's download identity, not authentication.
    with path.open('rb') as source:
        digest = sha1(usedforsecurity=False)
        for block in iter(lambda: source.read(1 << 20), b''):
            digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError('download does not match the pinned publisher hash')
        source.seek(0)
        with ZipFile(source) as archive:
            names = archive.namelist()
            prefix = prefix.rstrip('/') + '/'
            if not prefix.startswith('assets/') or '/textures/item/' not in prefix:
                raise ValueError('use an explicit assets/*/textures/item namespace')
            items = [name for name in names if name.startswith(prefix) and name.endswith('.png')]
            if not items or len(set(items)) != len(items):
                raise ValueError('missing item folder or ambiguous duplicate members')
            all_names = set(names)
            histogram: Counter[str] = Counter()
            animation_strips = 0
            for name in items:
                w, h = dimensions(archive, name)
                histogram[f'{w}x{h}'] += 1
                if f'{name}.mcmeta' in all_names:
                    metadata = json.loads(archive.read(f'{name}.mcmeta'))
                    animation_strips += int(isinstance(metadata.get('animation'), dict) and h > w)
            return {'sha1': expected, 'namespace': prefix, 'png_files': len(items),
                    'dimensions': dict(sorted(histogram.items())), 'tall_animation_strips': animation_strips}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip', type=Path)
    parser.add_argument('namespace')
    parser.add_argument('sha1')
    args = parser.parse_args()
    print(json.dumps(measure(args.zip, args.namespace, args.sha1), indent=2))


if __name__ == '__main__':
    main()
