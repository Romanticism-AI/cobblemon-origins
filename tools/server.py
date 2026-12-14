"""Build the dedicated-server jar with pinned artifacts and run isolated Fabric GameTests."""
import cosmetics
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
DEPS = BUILD / 'deps'
LOCK = ROOT / 'tools/server.lock'
DEV = BUILD / sha256(LOCK.read_bytes()).hexdigest()[:16]


def fetch(row):
    digest, filename, url = row.split()
    path = DEPS / filename
    if not path.exists() or sha256(path.read_bytes()).hexdigest() != digest:
        temp = path.with_suffix('.part')
        subprocess.run(['curl', '-fsSL', '--retry', '3', '--max-time', '300', url, '-o', temp], check=True)
        if sha256(temp.read_bytes()).hexdigest() != digest:
            raise ValueError('Checksum mismatch: ' + filename)
        temp.replace(path)


def remap(source, target, mapping, before, after, *classpath):
    pending = target.with_suffix('.tmp.jar')
    pending.unlink(missing_ok=True)
    subprocess.run(['java', '-Xmx2G', '-jar', DEPS/'remap.jar', source, pending,
                    DEV/mapping, before, after, *classpath], check=True)
    pending.replace(target)


def prepare():
    DEPS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, LOCK.read_text().splitlines()))
    DEV.mkdir(exist_ok=True)
    if (DEV/'ready').exists():
        return
    for mapping in ('inter', 'yarn'):
        with ZipFile(DEPS/(mapping+'.jar')) as z:
            (DEV/mapping).write_bytes(z.read('mappings/mappings.tiny'))
    with ZipFile(DEPS/'server.jar') as z:
        for name in z.namelist():
            if name.endswith('.jar'):
                dest = 'vanilla.jar' if name.startswith('META-INF/versions/') else Path(name).name
                (DEV/dest).write_bytes(z.read(name))
    remap(DEV/'vanilla.jar', DEV/'inter.jar', 'inter', 'official', 'intermediary')
    remap(DEV/'inter.jar', DEV/'game.jar', 'yarn', 'intermediary', 'named')
    with ZipFile(DEPS/'cobblemon.jar') as cob, ZipFile(DEPS/'fabric-api.jar') as fabric, \
            ZipFile(DEPS/'gametest.jar') as tests, ZipFile(DEV/'api.jar', 'w') as api:
        def classes(source):
            for name in source.namelist():
                if not name.endswith('package-info.class') and name.endswith('.class') and name.startswith(('net/fabricmc/', 'com/cobblemon/')):
                    api.writestr(name, source.read(name))
        classes(cob)
        classes(tests)
        for name in fabric.namelist():
            if name.endswith('.jar'):
                with ZipFile(BytesIO(fabric.read(name))) as module:
                    classes(module)
        kotlin = next(n for n in cob.namelist() if 'fabric-language-kotlin-' in n)
        with ZipFile(BytesIO(cob.read(kotlin))) as kt:
            for name in kt.namelist():
                if 'kotlin-stdlib-' in name and name.endswith('.jar'):
                    (DEV/Path(name).name).write_bytes(kt.read(name))
    remap(DEV/'api.jar', DEV/'mods.jar', 'yarn', 'intermediary', 'named', DEV/'inter.jar')
    (DEV/'ready').touch()


def build(module, source_sets, output):
    classes = BUILD / module
    if classes.exists():
        shutil.rmtree(classes)
    classes.mkdir()
    cp = [p for p in DEV.glob('*.jar') if p.name not in {'api.jar','vanilla.jar','inter.jar'}]
    cp.extend([DEPS/'fabric-loader.jar', BUILD/'server'])
    sources = [p for s in source_sets for p in (ROOT/'src'/s/'java').rglob('*.java')]
    subprocess.run(['javac', '-proc:none', '--release', '21', '-encoding', 'UTF-8',
                    '-cp', os.pathsep.join(map(str, cp)), '-d', classes, *sources], check=True)
    raw = BUILD / (module+'-dev.jar')
    with ZipFile(raw, 'w', ZIP_DEFLATED) as jar:
        for path in classes.rglob('*.class'):
            jar.write(path, path.relative_to(classes).as_posix())
        jar.write(ROOT/'src'/module/'resources/fabric.mod.json', 'fabric.mod.json')
        if module == 'server':
            cosmetics.bundle(jar)
            for path in (ROOT/'content').glob('*.tsv'):
                jar.write(path, 'origins/'+path.name)
    remap(raw, BUILD/output, 'yarn', 'named', 'intermediary', DEV/'game.jar', DEV/'mods.jar', *([BUILD/'server-dev.jar'] if module=='gametest' else []))
    print('Built', output, flush=True)


def test():
    cp = [DEPS/n for n in ['fabric-loader.jar','inter.jar','sponge-mixin.jar','server.jar']]
    cp.extend(DEPS.glob('asm*.jar'))
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        mods = Path(tmp)/'mods'
        mods.mkdir()
        for path in [DEPS/'fabric-api.jar', DEPS/'gametest.jar', DEPS/'cobblemon.jar',
                     BUILD/'origins.jar', BUILD/'origins-tests.jar']:
            shutil.copy2(path, mods)
        (Path(tmp)/'server.properties').touch()
        for phase in ('initial','reopen'):
            report = BUILD/('gametest-'+phase+'.xml')
            report.unlink(missing_ok=True)
            subprocess.run(['java', '-Xmx3G', '-Dfabric-api.gametest', '-Dfabric-api.gametest.report-file='+str(report),
                            '-Dorigins.reopen='+str(phase=='reopen').lower(),
                            '-cp', os.pathsep.join(map(str, cp)), 'net.fabricmc.loader.impl.launch.knot.KnotServer',
                            'nogui'], cwd=tmp, check=True, timeout=240)
            cases = list(ElementTree.parse(report).iter('testcase'))
            expected = {'encounter','journey','saveandreload','restrictions','techniques','sharedvein','classskills','workshop','skillcommands','collection'}
            found = {case.attrib['name'].split('.')[-1].lower() for case in cases}
            if not expected.issubset(found) or any(len(case) for case in cases):
                raise RuntimeError('GameTests missing, skipped or failed')
            print('PASS:', len(cases), 'Fabric GameTests', phase, flush=True)


if __name__ == '__main__':
    prepare()
    build('server', ['main', 'server'], 'origins.jar')
    if '--test' in sys.argv:
        build('gametest', ['gametest'], 'origins-tests.jar')
        test()
