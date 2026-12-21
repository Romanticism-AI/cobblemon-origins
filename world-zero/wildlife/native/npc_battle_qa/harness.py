"""Build/stage a fresh, exact loopback NPC-only proof. No server starts at stage."""
import argparse
from hashlib import file_digest, sha256
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from time import monotonic, sleep
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

TREE = 'caeb582b9fdbe76cfe31e9f7f508a04fa4ddd3c4508a67ad42b649b1321eafee'
LEASE = 'origins-private-npc-engine-negative-v1'
STAGED = ('.fabric/server', '.fabric/remappedJars', '.fabric/processedMods',
          'libraries', 'versions', 'showdown', 'mods/fabric-api-0.116.19+1.21.1.jar',
          'mods/Cobblemon-fabric-1.8.4+1.21.1.jar', 'fabric-server.jar')
HERE = Path(__file__).resolve().parent
FRESH = 'origins-npc-negative-'

def files(root):
    for name in STAGED:
        source = root / name
        if not source.exists() or source.resolve() != source:
            raise ValueError(f'missing or symlink cache path: {source}')
        for path in sorted(source.rglob('*')) if source.is_dir() else [source]:
            if path.is_symlink() or (not path.is_file() and not path.is_dir()):
                raise ValueError(f'nonregular cache path: {path}')
            if path.is_file():
                yield path

def digest(root):
    accumulator = sha256()
    for path in files(root):
        with path.open('rb') as stream:
            value = file_digest(stream, 'sha256').hexdigest()
        accumulator.update(f'{path.relative_to(root).as_posix()}\0{value}\n'.encode())
    return accumulator.hexdigest()

def guard_cache(root):
    if digest(root) != TREE:
        raise ValueError('exact private dependency cache required')

def settings(port):
    if not 1024 <= port <= 65535:
        raise ValueError('unprivileged loopback port required')
    return f"""server-ip=127.0.0.1
server-port={port}
online-mode=true
white-list=true
enforce-whitelist=true
enable-rcon=false
enable-query=false
enable-status=false
level-name=private-npc-world
level-type=minecraft:flat
level-seed=71084
generate-structures=false
view-distance=3
simulation-distance=3
gamemode=survival
"""

def stage(cache, jdk, out, port, source=HERE):
    config = settings(port)
    if not out.name.startswith(FRESH) or out.exists():
        raise ValueError('unused dedicated output with reserved prefix required')
    guard_cache(cache)
    with tempfile.TemporaryDirectory() as temporary:
        classes = Path(temporary)
        cp = ':'.join(str(p) for p in files(cache) if p.suffix=='.jar' and
                      p.relative_to(cache).parts[0] in ('.fabric', 'libraries', 'mods'))
        subprocess.run([jdk/'bin/javac', '--release','21','-proc:none','-cp',cp,'-d',classes,
                        source.parent/'WildDropEndObserver.java', source.parent/'NativeBattleEndIngress.java', source.parent/'PrivateNpcBattleNegative.java',
                        source.parent/'NpcBattleProgress.java', source.parent/'DeferredNativeNpcChoice.java',
                        source/'PrivateNpcBattleBoot.java',
                        *(source.parent/'signed_population'/f'SignedPopulation{name}.java' for name in
                          ('Site','Journal','IdentityFence','CaptureExclusion','DefeatEligibility','BoundDefeat','LateMap','FinalMap'))], check=True)
        out.mkdir(mode=0o700)
        try:
            for path in files(cache):
                destination=out/path.relative_to(cache)
                destination.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(path,destination)
            guard_cache(out)
            with ZipFile(out/'mods/origins-private-npc-proof.jar','x') as z:
                for path in [*sorted(classes.rglob('*.class')),source/'fabric.mod.json']:
                    name=path.name if path.suffix=='.json' else path.relative_to(classes).as_posix()
                    z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),path.read_bytes(),compress_type=ZIP_DEFLATED)
            (out/'server.properties').write_text(config)
            (out/'whitelist.json').write_text('[]\n')
            with (out/'mods/origins-private-npc-proof.jar').open('rb') as stream:
                mod_hash=file_digest(stream,'sha256').hexdigest()
            (out/'.npc-proof-disposable').write_text(f'{port}\n{mod_hash}\n')
        except BaseException:
            shutil.rmtree(out)
            raise

def run(jdk, out, approval, trace_progress=False, native_choice_barrier=False):
    if approval!=LEASE or not out.name.startswith(FRESH) or (out/'private-npc-world').exists():
        raise ValueError('explicit private run consent and fresh staged instance required')
    port, mod_hash=(out/'.npc-proof-disposable').read_text().splitlines()
    if (out/'server.properties').read_text()!=settings(int(port)) or (out/'whitelist.json').read_text()!='[]\n':
        raise ValueError('altered server scope')
    guard_cache(out)
    if sorted(p.name for p in (out/'mods').iterdir()) != sorted(
        [Path(x).name for x in STAGED if x.startswith('mods/')]+['origins-private-npc-proof.jar']):
        raise ValueError('unexpected optional mods')
    with (out/'mods/origins-private-npc-proof.jar').open('rb') as stream:
        if file_digest(stream,'sha256').hexdigest()!=mod_hash:
            raise ValueError('altered fixture jar')
    allowed={Path(name).parts[0] for name in STAGED}|{'server.properties','whitelist.json','.npc-proof-disposable'}
    if {p.name for p in out.iterdir()}!=allowed:
        raise ValueError('not a pristine stage')
    (out/'eula.txt').write_text('eula=true\n')
    log=out/'native-attempt.log'
    with log.open('xb') as sink:
        process=subprocess.Popen([jdk/'bin/java','-Xms512m','-Xmx2304m',
                                  '-Dorigins.npc.lease='+LEASE,
                                  *(['-Dorigins.npc.traceProgress=true'] if trace_progress else []),
                                  *(['-Dorigins.npc.deferNativeChoice=true'] if native_choice_barrier else []),
                                  '-jar','fabric-server.jar','nogui'],
                                 cwd=out,stdin=subprocess.PIPE,stdout=sink,stderr=subprocess.STDOUT)
        deadline=monotonic()+180
        try:
            while process.poll() is None and monotonic()<deadline:
                if 'ORIGINS_NPC_NEGATIVE_RESULT ' in log.read_text(errors='replace'): break
                sleep(1)
        finally:
            if process.poll() is None:
                try:
                    process.stdin.write(b'stop\n')
                    process.stdin.flush()
                    process.wait(25)
                except (BrokenPipeError,subprocess.TimeoutExpired):
                    process.kill()
                    process.wait()
    evidence=log.read_text(errors='replace')
    if process.returncode or not re.search(r'ORIGINS_NPC_NEGATIVE_RESULT PASS .*ticks=',evidence):
        raise SystemExit('native qualification did not pass; retained exact attempt log')
    print('NPC-only engine negative passed; no player eligibility or award proven:',log)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    p=parser.add_subparsers(dest='action',required=True)
    s=p.add_parser('stage')
    for key in ('cache','jdk','out'): s.add_argument('--'+key,type=Path,required=True)
    s.add_argument('--port',type=int,default=25589)
    r=p.add_parser('run')
    for key in ('jdk','out'): r.add_argument('--'+key,type=Path,required=True)
    r.add_argument('--approve-only-this-fixture',required=True)
    r.add_argument('--trace-progress',action='store_true')
    r.add_argument('--native-choice-barrier',action='store_true')
    a=parser.parse_args()
    if a.action=='stage': stage(a.cache.absolute(),a.jdk.absolute(),a.out.absolute(),a.port)
    else: run(a.jdk.absolute(),a.out.absolute(),a.approve_only_this_fixture,a.trace_progress,a.native_choice_barrier)
