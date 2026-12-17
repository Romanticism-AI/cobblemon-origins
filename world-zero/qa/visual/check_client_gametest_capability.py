"""Identify client GameTest support in the exact Fabric dependency, without running Java."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
LOCK=json.loads((ROOT/'platform/platform-lock.json').read_text())
MODULE='fabric-client-gametest-api-v1'


def understand(jar, expected):
    digest=sha256(jar.read_bytes()).hexdigest()
    if digest!=expected:
        raise ValueError('Fabric API differs from the approved platform lock')
    with ZipFile(jar) as archive:
        declared=json.loads(archive.read('fabric.mod.json'))
        files={f.filename for f in archive.infolist() if f.filename.startswith('META-INF/jars/')}
        declared_files={entry['file'] for entry in declared.get('jars',[])}
        matches=sorted(f for f in files|declared_files if MODULE in f.lower())
    return {'schema':'origins/pinned-fabric-client-gametest-capability/1',
            'minecraft_version':LOCK['minecraft'],'api_sha256':digest,
            'client_gametest_in_pinned_api_jar':bool(matches),'matched_members':matches,
            'screenshot_captured':False,'native_client_started':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('api_jar',type=Path)
    a=p.parse_args()
    expected=next(x['sha256'] for x in LOCK['artifacts'] if x.get('id')=='fabric-api')
    print(json.dumps(understand(a.api_jar,expected),indent=2))
