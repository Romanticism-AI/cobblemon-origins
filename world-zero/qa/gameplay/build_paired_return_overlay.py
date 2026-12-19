"""Rebuild the qualified paired-room fixture from exact archived room metadata."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'/'starter'))
from build_starter import SITES, build

HOST='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
ROOM='ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Room-Authority-OFF.zip'


def export(archive,out):
    raw=archive.read_bytes()
    if sha256(raw).hexdigest()!=HOST:
        raise ValueError('expected exact reviewed historical room fixture')
    with ZipFile(BytesIO(raw)) as z, ZipFile(BytesIO(z.read(ROOM))) as orig:
        contract=json.loads(orig.read('room-contract.json'))
    rooms=contract['rooms']
    if (not contract['verifiedGeometry'] or not contract['privateHooks'] or contract['liveAuthority']
            or contract['nativeVictory'] or set(rooms)!=set(SITES)):
        raise ValueError('unexpected exact archived room contract')
    with TemporaryDirectory() as tmp:
        directory=Path(tmp)
        build(directory,rooms,verified=True,hooks=True,archive_presentation=True)
        with ZipFile(out,'x') as result:
            for member in sorted(directory.rglob('*')):
                if member.is_file():
                    entry=ZipInfo(member.relative_to(directory).as_posix(),(2026,1,1,0,0,0))
                    result.writestr(entry,member.read_bytes(),ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    export(args.archive,args.output)
