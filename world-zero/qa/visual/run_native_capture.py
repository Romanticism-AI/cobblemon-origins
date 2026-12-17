"""One bounded native Fabric visual capture on an explicitly authorized licensed host."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
from urllib.parse import urlsplit

from check_capture import inspect
from stage_visual_save import stage

CLIENT = Path(__file__).resolve().parent / 'client'
CONFIRMATION = 'owned-licensed-dev-client'
SCREEN = '-screen 0 1280x720x24'
PROJECT_FILES = (
    'settings.gradle', 'build.gradle', 'src/main/resources/fabric.mod.json',
    'src/main/java/origins/visual/GantryCapture.java',
)
# Fixed shell source. Every path/argument is supplied positionally, never interpolated.
GLX_AND_GRADLE = '''
set -eu
glxinfo -B >"$1"
grep -Ei 'OpenGL renderer.*llvmpipe' "$1"
shift
exec "$@"
'''


def default_environment(root):
    # Do not carry arbitrary tokens, launcher sessions, Gradle config, agents
    # or injected Java flags from the operator's ambient shell into the client.
    env = {k: v for k, v in os.environ.items() if k in {'PATH', 'JAVA_HOME', 'LANG', 'LC_ALL', 'TZ'}}
    for k in ('HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy'):
        if k in os.environ:
            parsed = urlsplit(os.environ[k])
            if parsed.scheme in ('http','https') and parsed.hostname and parsed.username is None and parsed.password is None:
                env[k] = os.environ[k]
    for k in ('NO_PROXY','no_proxy'):
        if k in os.environ:
            env[k] = os.environ[k]
    env.update(HOME=str(root/'home'), GRADLE_USER_HOME=str(root/'gradle-home'),
               TMPDIR=str(root/'tmp'), LIBGL_ALWAYS_SOFTWARE='1', GALLIUM_DRIVER='llvmpipe',
               OMP_NUM_THREADS='2', LP_NUM_THREADS='2')
    return env


def bounded_process(args, *, cwd, env, log, seconds):
    with log.open('xb') as out:
        with subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                              env=env, cwd=cwd, start_new_session=True) as process:
            try:
                return process.wait(timeout=seconds)
            except BaseException:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                raise


def prepare_project(root):
    # Fresh dedicated workspace. No shell uses existing client profiles or saves.
    root.mkdir(mode=0o700)
    for name in ('home', 'gradle-home', 'tmp'):
        (root/name).mkdir(mode=0o700)
    project = root/'project'
    project.mkdir()
    for name in PROJECT_FILES:
        dst = project/name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(CLIENT/name, dst)
    return project


def plan():
    return {
        'schema': 'origins/owned-native-capture-plan/1',
        'nativeLaunchPerformed': False,
        'executionRequiresExplicitAuthorizedLicensedDevHost': CONFIRMATION,
        'dependencies': ['Java 21', 'Gradle 8.12', 'xvfb-run', 'Xvfb', 'xauth', 'Mesa glxinfo/llvmpipe'],
        'display': SCREEN, 'client': '1.21.1 local integrated, no LAN',
        'outputs': ['gantry-east.png','gantry-west.png','capture.json','capture-audit.json'],
    }


def run(creative_archive, root, revision, terrain_sha256, gradle, seconds,
        *, confirmation, runner=bounded_process):
    if confirmation != CONFIRMATION:
        raise ValueError('Native launch requires an explicit authorized, licensed development host')
    if not 30 <= seconds <= 1200:
        raise ValueError('Use a finite capture limit from 30 to 1200 seconds')
    gradle = gradle.resolve(strict=True)
    if not gradle.is_file() or not os.access(gradle, os.X_OK):
        raise ValueError('Provide the local Gradle 8.12 executable')
    for name in ('bash','xvfb-run','Xvfb','xauth','glxinfo','java'):
        if shutil.which(name) is None:
            raise ValueError(f'Missing host prerequisite: {name}')
    root = root.absolute()
    project = prepare_project(root)
    stage(creative_archive, project/'run', revision, terrain_sha256)
    env = default_environment(root)
    version_log = root/'gradle-version.log'
    if runner([str(gradle),'--version'],cwd=project,env=env,log=version_log,seconds=30) != 0:
        raise ValueError('Gradle version probe failed')
    version = version_log.read_text('utf-8',errors='replace')
    if not re.search(r'^Gradle 8\.12\s*$', version, re.MULTILINE):
        raise ValueError('Exact Gradle 8.12 is required')
    glx_log = root/'glx.txt'
    args = ['xvfb-run','-a','-s',SCREEN,'bash','-c',GLX_AND_GRADLE,'origins-visual',str(glx_log),
            str(gradle),'--no-daemon','-PoriginsVisual=true','runClient']
    if runner(args,cwd=project,env=env,log=root/'capture-console.log',seconds=seconds) != 0:
        raise ValueError('Native graphics/client process failed; inspect the local console log')
    if not glx_log.is_file() or not re.search(r'OpenGL renderer.*llvmpipe',
            glx_log.read_text('utf-8',errors='replace'), re.IGNORECASE):
        raise ValueError('Owned Xvfb did not prove an llvmpipe renderer')
    results = project/'run'/'capture-results'
    audit = inspect(results, revision, terrain_sha256)
    # Never turn stage, successful Gradle exit, GLX, or fixtures into a frame.
    with (results/'capture-audit.json').open('x',encoding='utf-8') as out:
        json.dump(audit,out,indent=2)
        out.write('\n')
    return results


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--plan',action='store_true',help='Print prerequisites; never execute')
    p.add_argument('--creative-archive',type=Path)
    p.add_argument('--out',type=Path,help='A new disposable workspace')
    p.add_argument('--revision')
    p.add_argument('--terrain-sha256')
    p.add_argument('--gradle',type=Path)
    p.add_argument('--timeout-seconds',type=int,default=900)
    p.add_argument('--confirm-environment',help='Operator explicitly confirms this host is authorized and licensed')
    a=p.parse_args()
    inputs=(a.creative_archive,a.out,a.revision,a.terrain_sha256,a.gradle)
    if a.plan and not any(inputs) and a.confirm_environment is None:
        print(json.dumps(plan(),indent=2))
        return 0
    if a.plan or not all(inputs):
        p.error('Supply a complete capture request, or --plan alone')
    try:
        result=run(*inputs,a.timeout_seconds,confirmation=a.confirm_environment)
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:
        p.exit(1,f'Native visual capture not verified: {e}\n')
    print(result)
    return 0


if __name__=='__main__':
    raise SystemExit(main())
