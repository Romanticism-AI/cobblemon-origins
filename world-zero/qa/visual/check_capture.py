"""Validate a proof bundle from the owned native renderer; cannot create frames."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
import re

from PIL import Image

WIDTH, HEIGHT = 1280, 720
POSES = {
    'gantry-east.png': (-987.5, 95.0, 625.5, -90.0, 9.0),
    'gantry-west.png': (-987.5, 95.0, 625.5, 90.0, 9.0),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return sha256(data).hexdigest()


def read_file(p, limit):
    require(p.is_file() and not p.is_symlink() and 0 < p.stat().st_size <= limit, f'Unsafe or missing {p.name}')
    return p.read_bytes()


def inspect(root, revision, source_hash):
    require(root.is_dir() and not root.is_symlink(), 'Choose an owned results directory')
    require(re.fullmatch('[a-f0-9]{40}', revision) and re.fullmatch('[a-f0-9]{64}', source_hash),
            'Expected trusted source revision and map archive SHA-256')
    doc = json.loads(read_file(root / 'capture.json', 20_000))
    require(doc.get('schema') == 'origins/client-visual-capture/1'
            and doc.get('revision') == revision and doc.get('terrainArchiveSha256') == source_hash
            and doc.get('minecraft') == '1.21.1'
            and doc.get('worldMode') == 'local-integrated-no-lan'
            and doc.get('activeHud') is False
            and isinstance(doc.get('renderer'), str) and 'llvmpipe' in doc['renderer'].lower(),
            'Wrong source, version, mode, or renderer contract')
    frames = doc.get('frames', {})
    require(isinstance(frames, dict) and set(frames) == set(POSES), 'Expected exactly the two reviewed shots')
    downloads = {}
    visual_proxies = set()
    for file, pose in POSES.items():
        entry = frames[file]
        require(isinstance(entry, dict) and entry.get('width') == WIDTH and entry.get('height') == HEIGHT
                and entry.get('sixCalciteFloors') is True and entry.get('twelveClearCells') is True
                and entry.get('readyAfterRenderedFrames', 0) >= 10,
                f'Missing real pose witnesses or render readiness for {file}')
        coords = entry.get('camera', [])
        require(isinstance(coords, list) and len(coords) == len(pose)
                and all(type(a) in (int, float) and math.isfinite(a) and abs(a-b) <= 0.15
                        for a, b in zip(coords, pose)), f'Unexpected Gantry view: {file}')
        picture = root / file
        raw = read_file(picture, 12_000_000)
        require(sha(raw) == entry.get('sha256'), f'Capture digest mismatch: {file}')
        from io import BytesIO
        with Image.open(BytesIO(raw)) as im:
            require(im.format == 'PNG' and im.size == (WIDTH, HEIGHT) and im.mode in ('RGB', 'RGBA'),
                    f'Wrong PNG encoding or dimensions: {file}')
            proxy = im.convert('RGB').resize((64, 36))
            colors = proxy.getcolors(64*36)
            require(len(colors) >= 24 and max(count for count, _ in colors) < 1920,
                    f'Frame appears empty or monochrome: {file}')
            visual_proxies.add(sha(proxy.tobytes()))
        downloads[file] = entry['sha256']
    require(len(visual_proxies) == 2, 'Both PNGs show the same view')
    return {'schema': 'origins/client-visual-capture-audit/1', 'receiptAndPixelChecksPassed': True,
            'imageHashes': downloads, 'revision': revision, 'terrainArchiveSha256': source_hash,
            'aestheticQualityApproved': False, 'authenticatedGameplayTested': False}


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--revision', required=True)
    p.add_argument('--terrain-sha256', required=True)
    a = p.parse_args()
    print(json.dumps(inspect(a.root, a.revision, a.terrain_sha256), indent=2))
