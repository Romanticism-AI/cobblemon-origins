"""Create a disposable, loopback-only Java 1.21.1 CI fixture, never a deployment."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rehearsal_doctor import inspect
from verify_with_minecraft import SERVER_SHA256, server

WORLD = 'ORIGINS-Private-Rehearsal'


def prepare(archive, root, source_jar):
    root.mkdir(mode=0o700)
    with ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) > 100 or sum(e.file_size for e in entries) > 96_000_000:
            raise ValueError('Oversize rehearsal ZIP')
        if len({e.filename for e in entries}) != len(entries):
            raise ValueError('Duplicate fixture members')
        for entry in entries:
            posix = PurePosixPath(entry.filename)
            if (posix.is_absolute() or '..' in posix.parts or entry.is_dir()
                    or stat.S_ISLNK(entry.external_attr >> 16) or '\\' in entry.filename):
                raise ValueError('Unsafe fixture entry')
            z.extract(entry, root)
    shutil.copyfile(root / 'server.properties.example', root / 'server.properties')
    shutil.copyfile(root / 'whitelist.json.example', root / 'whitelist.json')
    inspect(root)
    # This pack uses the Cobblemon entity registry; don't load it in Vanilla.
    # Keep the exact source pack hash in the rehearsals, exclude it only here.
    (root / WORLD / 'datapacks' / 'ORIGINS-Field-Signs-OFF.zip').unlink()
    jar = source_jar.read_bytes() if source_jar else server()
    if hashlib.sha256(jar).hexdigest() != SERVER_SHA256:
        raise ValueError('Invalid official 1.21.1 server digest')
    (root / 'server.jar').write_bytes(jar)
    (root / 'source.sha256').write_text(hashlib.sha256(archive.read_bytes()).hexdigest() + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('archive', type=Path)
    p.add_argument('fresh_root', type=Path)
    p.add_argument('--server-jar', type=Path)
    args = p.parse_args()
    prepare(args.archive, args.fresh_root, args.server_jar)
