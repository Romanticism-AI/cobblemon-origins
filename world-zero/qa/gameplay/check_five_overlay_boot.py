"""Start the exact five-overlay rehearsal, without arming any feature or joining."""

import argparse
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from preflight_private_overlay_set import HOSTED, OVERLAYS, digest, need, verify_rehearsals
from prepare import WORLD, prepare
from run_alpha_onboarding_headless import Console

GATES = ('owrg_ctl', 'owhl_ctl', 'ofrw_ctl', 'owfw_ctl', 'owcr_ctl', 'owca_gate', 'owpa_gate')
SEALED = {'online-mode': 'true', 'white-list': 'true', 'enforce-whitelist': 'true',
          'enforce-secure-profile': 'true', 'server-ip': '127.0.0.1',
          'enable-rcon': 'false', 'enable-query': 'false', 'enable-command-block': 'false'}
READY = re.compile(r'Done \([\d.]+s\)!')
NO_PLAYERS = re.compile(r'There are 0 of a max of \d+ players online')
SAVED = 'ThreadedAnvilChunkStorage: All dimensions are saved'
PARSE_ERROR = re.compile(r'failed to (?:parse|load).*?(?:function|data.?pack)|'
                         r'(?:function|data.?pack).*?failed to (?:parse|load)', re.I)


def local_port():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        return listener.getsockname()[1]


def sealed_config(path):
    properties = dict(line.split('=', 1) for line in path.read_text().splitlines() if '=' in line)
    need(all(properties.get(k) == v for k, v in SEALED.items()), 'unsafe fixture server configuration')
    properties['server-port'] = str(local_port())
    path.write_text(''.join(f'{k}={v}\n' for k, v in properties.items()))


def run(root, java):
    command = [java, '-Xms512m', '-Xmx2300m', '-jar', 'server.jar', 'nogui']
    with subprocess.Popen(command, cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors='replace', bufsize=1) as child:
        console = Console(child)
        try:
            console.wait(lambda line: READY.search(line), 'official game startup', 120)
            console.send('datapack list enabled')
            packs = console.wait(lambda line: 'enabled' in line and '[vanilla' in line, 'enabled datapacks')
            need(all('[file/'+name+' (world)' in packs for name in OVERLAYS), 'five exact overlays not simultaneously enabled')
            gates = {name: console.score('#armed', name) for name in GATES}
            need(set(gates.values()) == {0}, 'an optional or admission gate armed itself')
            console.send('list')
            console.wait(lambda line: NO_PLAYERS.search(line), 'zero joined players')
            console.send('stop')
            console.wait(lambda line: SAVED in line, 'clean save', 45)
            need(child.wait(timeout=10) == 0, 'Minecraft did not exit cleanly')
            need(not any(PARSE_ERROR.search(line) for line in console.lines), 'Minecraft rejected a function or datapack')
            return gates
        except Exception:
            if child.poll() is None:
                child.kill()
            print(''.join(console.lines[-35:]), file=sys.stderr)
            raise


def check(hosted, candidate, overlay_dir, server_jar, java):
    sha, _, changed = verify_rehearsals(hosted, candidate)
    sources = [overlay_dir/name for name in OVERLAYS]
    need(all(digest(p) == OVERLAYS[p.name] for p in sources), 'only the five exact reviewed overlays may launch')
    with TemporaryDirectory(prefix='origins-five-overlay-private-boot-') as tmp:
        root = Path(tmp)/'fresh'
        prepare(candidate, root, server_jar)
        need((root/'source.sha256').read_text().strip() == sha, 'rehearsal changed during staging')
        sealed_config(root/'server.properties')
        pack_dir = root/WORLD/'datapacks'
        for path in sources:
            raw = path.read_bytes()
            with (pack_dir/path.name).open('xb') as f:
                f.write(raw)
            need(digest(pack_dir/path.name) == OVERLAYS[path.name], 'overlay changed during staging')
        need((root/'whitelist.json').read_text().strip() == '[]', 'fresh whitelist must be empty')
        (root/'eula.txt').write_text('eula=true\n')
        first = run(root, java)
        second = run(root, java)
    return {
        'schema': 'origins/five-overlays-sealed-boot/1', 'rehearsalSha256': sha,
        'baselineSha256': HOSTED, 'changedAnvilChunks': changed, 'loadedOverlaySha256': OVERLAYS,
        'runtime': 'Vanilla Java 1.21.1', 'onlineMode': True, 'whitelistRequired': True, 'whitelistEntries': 0,
        'firstCleanSaveAndExit': True, 'secondCleanSaveAndExit': True,
        'gateScoresBeforeStop': first, 'gateScoresAfterRestart': second, 'joinedPlayers': 0,
        'gameplayVerified': False, 'cobblemonLoaded': False,
    }


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('hosted', 'candidate', 'overlay-dir', 'server-jar', 'report'):
        p.add_argument('--'+key, required=True, type=Path)
    p.add_argument('--java', default='java')
    p.add_argument('--accept-eula-for-this-fixture', required=True, action='store_true')
    a = p.parse_args()
    if a.report.exists():
        p.error('report must be a new path')
    result = check(a.hosted, a.candidate, a.overlay_dir, a.server_jar, a.java)
    with a.report.open('x') as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write('\n')
