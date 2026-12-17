"""Validate a pack with Minecraft Java 1.21.1 parsers, without starting a server."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

if __package__:
    from .check_pack_set import inspect
else:
    from check_pack_set import inspect

VERSION = '1.21.1'
MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
SERVER_SHA256 = 'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
JAR_PATH = re.compile(r'(?:META-INF/(?:libraries|versions)/)[a-zA-Z0-9_.+/-]+\.jar\Z')


def fetch(url):
    with urlopen(url, timeout=45) as response:
        return response.read()


def server():
    version = next(v for v in json.loads(fetch(MANIFEST))['versions'] if v['id'] == VERSION)
    data = fetch(version['url'])
    if hashlib.sha1(data).hexdigest() != version['sha1']:
        raise SystemExit('Official version manifest digest mismatch')
    return fetch(json.loads(data)['downloads']['server']['url'])


def audit(pack, java, jar, addons=()):
    packs = (pack, *addons)
    counts = inspect(packs)
    print('Pack-set audit: %d functions, %d function tags, %d checked references.' % counts, flush=True)
    payload = jar.read_bytes() if jar else server()
    if hashlib.sha256(payload).hexdigest() != SERVER_SHA256:
        raise SystemExit(f'Expected unmodified official Minecraft Java {VERSION} server JAR')
    source = Path(__file__).resolve().with_name('VanillaPackAudit.java')
    with tempfile.TemporaryDirectory(prefix='origins-minecraft-audit-') as temp:
        root = Path(temp)
        bundle = root / 'server.jar'
        bundle.write_bytes(payload)
        classpath = []
        with ZipFile(bundle) as members:
            for entry in members.infolist():
                if JAR_PATH.fullmatch(entry.filename) and '..' not in Path(entry.filename).parts:
                    classpath.append(members.extract(entry, root))
        if not classpath:
            raise SystemExit('Minecraft Java bundle was empty')
        subprocess.run(
            [java, '-Xmx1400m', '-cp', os.pathsep.join(classpath), str(source), *(str(p.resolve()) for p in packs)],
            cwd=root, check=True, timeout=120,
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path, help='inner ORIGINS-World-Zero-1.21.1.zip')
    parser.add_argument('--addon-pack', action='append', default=[], type=Path, help='enable a Vanilla-compatible addon to audit its native commands and references')
    parser.add_argument('--java', default='java', help='JDK 21 Java executable')
    parser.add_argument('--server-jar', type=Path, help='optional local copy of the pinned official JAR')
    args = parser.parse_args()
    audit(args.pack, args.java, args.server_jar, args.addon_pack)
