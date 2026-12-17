#!/usr/bin/env bash
# Isolated exact candidate, installed as a replacement only under a temp root.
set -euo pipefail
if [[ $# != 5 || "$5" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REVIEWED_REHEARSAL_ZIP REPORT_JSON PINNED_SERVER_JAR_OR_DASH REVIEWED_REPLACEMENT_ZIP --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-blackglass-alias.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
python3 - "$root/fresh" "$4" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

root, replacement = map(Path, sys.argv[1:])
target = root / 'ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Blackglass-Copper-OFF.zip'
expected_base = 'edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf'
expected_original = '7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83'
expected_candidate = '41cca0cfe10746a008a49f82f555a8e5d1afb56fdd288c58c57fe99ee6c26786'
if (root / 'source.sha256').read_text().strip() != expected_base or sha256(target.read_bytes()).hexdigest() != expected_original:
    raise SystemExit('Prepared baseline is not the exact reviewed original')
data=replacement.read_bytes()
if sha256(data).hexdigest() != expected_candidate:
    raise SystemExit('Replacement is not the exact reviewed candidate')
tmp=target.with_suffix('.candidate')
with tmp.open('xb') as f:
    f.write(data)
tmp.replace(target)
PY
node "$suite/run.mjs" "$root/fresh" "$2" --blackglass-alias-only
