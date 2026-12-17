"""Own a fresh, no-account Fabric server process and emit the bounded evidence."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
from zipfile import ZipFile

import check_reedglass_headless as evidence
from rehearsal_doctor import inspect as inspect_rehearsal

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / 'platform/platform-lock.json').read_text())['artifacts']

# Byte-identical launch artifacts from a previously verified Fabric 1.1.2
# bootstrap. No remapped mods, config, world, keys or saved sessions are copied.
BOOTSTRAP_CACHE = {
    '1.21.1-server.jar': 'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb',
    'fabric-loader-server-0.20.1-minecraft-1.21.1.jar': '01e76d3036cf4634cc370258eef3cef8053b7a15de14e74244aedbb25b0a1f3e',
}


def stage_bootstrap_cache(substrate, root):
    fabric = substrate / '.fabric'
    location = fabric / 'server'
    if fabric.is_symlink() or location.is_symlink():
        raise ValueError('Fabric bootstrap cache cannot be redirected')
    sources = {name: location/name for name in BOOTSTRAP_CACHE}
    if not any(p.exists() or p.is_symlink() for p in sources.values()):
        return False
    for name, path in sources.items():
        if path.is_symlink() or not path.is_file():
            raise ValueError('Incomplete Fabric bootstrap cache')
        evidence.exact(path, BOOTSTRAP_CACHE[name])
    destination = root / '.fabric/server'
    destination.mkdir(parents=True, exist_ok=False)
    for name, path in sources.items():
        shutil.copyfile(path, destination/name)
    return True



def extract(archive, root):
    with ZipFile(archive) as source:
        entries = source.infolist()
        names = [e.filename for e in entries]
        if (len(entries) > 100 or len(names) != len(set(names))
                or sum(e.file_size for e in entries) > 96_000_000
                or any(n.startswith('/') or '\\' in n or '..' in Path(n).parts for n in names)):
            raise ValueError('Not a bounded fresh rehearsal ZIP')
        source.extractall(root)
    for name in ('server.properties', 'whitelist.json'):
        shutil.copyfile(root / (name + '.example'), root / name)
    inspect_rehearsal(root)


class IncompleteDiagnostic(RuntimeError):
    def __init__(self, status, ready, listener, sent, refused, timed_out):
        self.summary = {
            'processExitCode': status, 'reachedMinecraftReady': bool(ready),
            'listenerReady': bool(listener), 'sentDiagnosticCommands': bool(sent),
            'listenerRefused': bool(refused), 'probeWallTimeout': bool(timed_out),
        }
        super().__init__('Fabric server did not complete the diagnostic run: ' + json.dumps(self.summary))


def run(archive, substrate, sidecar, dungeons):
    with tempfile.TemporaryDirectory(prefix='origins-fabric-reedglass-') as tmp:
        root = Path(tmp)
        extract(archive, root)
        (root / 'mods').mkdir()
        for item in EXPECTED:
            src, dst = substrate / item['file'], root / item['file']
            evidence.exact(src, item['sha256'])
            shutil.copyfile(src, dst)
        # Optional official launcher cache from the same local test harness.
        # CI's launcher can populate this itself.
        for folder in ('libraries', 'versions'):
            cached = substrate / folder
            if cached.is_dir():
                shutil.copytree(cached, root / folder)
        used_cache = stage_bootstrap_cache(substrate, root)
        digest = sha256(sidecar.read_bytes()).hexdigest()
        shutil.copyfile(sidecar, root / 'mods' / evidence.SIDECAR)
        config = root / 'config' / 'origins-guardian-private'
        config.mkdir(mode=0o700, parents=True)
        (config / 'inbox').mkdir(mode=0o700)
        with (config / 'receipt.key').open('xb') as key:
            os.fchmod(key.fileno(), 0o600)
            key.write(os.urandom(32))
        for name, expected in evidence.PROOF.items():
            evidence.exact(dungeons / name, expected)
            shutil.copyfile(dungeons / name, config / name)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        props = root / 'server.properties'
        props.write_text(props.read_text().replace('server-port=25565\n', f'server-port={port}\n'))
        (root / 'ops.json').write_text('[]\n')
        log = root / 'stdout.log'
        eula = root / 'eula.txt'
        eula.write_text('eula=true\n')
        flags = [
            '-Dorigins.native.guardian.private=true',
            '-Dorigins.native.guardian.binding=canonical_late',
            '-Dorigins.native.guardian.completion=canonical_flag',
        ]
        try:
            with open(log, 'w') as dest, subprocess.Popen(
                ['java', '-Xmx3200m', *flags, '-jar', 'fabric-server.jar', 'nogui'],
                cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            ) as proc:
                expired = threading.Event()
                def expire():
                    if proc.poll() is None:
                        expired.set()
                        proc.kill()
                timer = threading.Timer(240, expire)
                timer.start()
                ready = listener = sent = refusal = False
                try:
                    for line in proc.stdout:
                        dest.write(line)
                        ready |= 'Done (' in line
                        listener |= evidence.READY in line
                        refusal |= 'Guardian handoff disabled or receipt refused' in line
                        if ready and not sent:
                            if listener:
                                proc.stdin.write('\n'.join(evidence.COMMANDS) + '\n')
                                proc.stdin.flush()
                                sent = True
                            elif refusal:
                                proc.stdin.write('stop\n')
                                proc.stdin.flush()
                                sent = True
                    status = proc.wait()
                    if status != 0 or not sent:
                        raise IncompleteDiagnostic(status, ready, listener, sent, refusal, expired.is_set())
                finally:
                    timer.cancel()
        finally:
            eula.unlink(missing_ok=True)
        try:
            report = evidence.inspect(root, log, digest)
        except ValueError as exc:
            raise RuntimeError(f'Native no-client evidence rejected: {exc}') from exc
        return {**report, 'sourceZipSha256': sha256(archive.read_bytes()).hexdigest(),
                'sidecarSha256': digest, 'verifiedBootstrapCacheUsed': used_cache}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('archive', 'substrate', 'sidecar', 'dungeons', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        report = run(args.archive, args.substrate, args.sidecar, args.dungeons)
    except Exception as exc:
        failed = {'schema': 'origins/headless-reedglass-no-client/1', 'passes': False,
                  'reason': type(exc).__name__}
        if isinstance(exc, IncompleteDiagnostic):
            # Record only owned process facts, never console/session content or keys.
            failed['diagnostics'] = exc.summary
        args.output.write_text(json.dumps(failed, indent=2) + '\n')
        raise
    args.output.write_text(json.dumps({**report, 'passes': True}, indent=2) + '\n')
    print(json.dumps(report, indent=2))
