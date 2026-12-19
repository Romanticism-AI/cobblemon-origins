#!/usr/bin/env bash
# Test-only wrapper for the previously approved 865e Vanilla disposable rehearsal.
set -euo pipefail
[[ $# == 4 && "$4" == --accept-eula-for-this-fixture ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-paired-return.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
[[ $(sha256sum -- "$1" | cut -d' ' -f1) == 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 ]]
python3 "$q/prepare.py" "$1" "$root/fresh" --server-jar "$3"
python3 "$q/build_paired_return_overlay.py" "$1" "$root/Controller.zip"
mv -- "$root/Controller.zip" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Room-Authority-OFF.zip"
python3 - "$root/fresh" <<'PY'
from pathlib import Path
import socket
import sys
root=Path(sys.argv[1])
config=root/'server.properties'
current=config.read_text()
if 'server-ip=127.0.0.1' not in current or 'level-name=ORIGINS-Private-Rehearsal' not in current:
    raise ValueError('expected exact local fixture configuration')
with socket.socket() as reservation:
    reservation.bind(('127.0.0.1',0))
    port=reservation.getsockname()[1]
    config.write_text(f"""server-ip=127.0.0.1
server-port={port}
online-mode=false
white-list=false
enforce-whitelist=false
enforce-secure-profile=false
enable-command-block=false
enable-rcon=false
enable-query=false
gamemode=adventure
force-gamemode=true
level-name=ORIGINS-Private-Rehearsal
max-players=3
view-distance=5
simulation-distance=3
""")
    (root/'eula.txt').write_text('eula=true\n')
PY
node "$q/verify_paired_return_865e.cjs" "$q/node_modules/mineflayer" "$root/fresh" "$1" "$2"
