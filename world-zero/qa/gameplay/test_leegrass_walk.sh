#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 6 || "$6" != --accept-eula-for-this-fixture ]]; then
  echo 'Usage: sealed-six.zip Leegrass-overlay.zip signed-plan.json report.json pinned-server.jar --accept-eula-for-this-fixture' >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-leegrass-walk.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
test "$(sha256sum "$1" | cut -d' ' -f1)" = 55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453
test "$(sha256sum "$2" | cut -d' ' -f1)" = 1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38
test "$(sha256sum "$3" | cut -d' ' -f1)" = f39e5781a366e4799b62580ab1669efc8e0f9c1f5d595405856d954a646f472f
python3 -B "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$5"
python3 -B - "$root/fresh" "$2" "$3" <<'PY'
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import sys
target,overlay,plan=map(Path,sys.argv[1:])
region='region/r.1.0.mca'
p=target/'ORIGINS-Private-Rehearsal'/region
if sha256(p.read_bytes()).hexdigest()!='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68':
    raise SystemExit('Unexpected earlier region')
with ZipFile(overlay) as z: raw=z.read(region)
if sha256(raw).hexdigest()!='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9':
    raise SystemExit('Unexpected exact Leegrass region')
p.write_bytes(raw)
(target/'Leegrass-Ordinary-Walk-Plan.json').write_bytes(plan.read_bytes())
PY
node "$suite/run.mjs" "$root/fresh" "$4" --leegrass-walk-only
