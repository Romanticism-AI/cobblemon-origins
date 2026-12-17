#!/usr/bin/env bash
# One explicitly authorized private Java fixture. Never use an existing save.
set -euo pipefail
if [[ $# != 4 || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 EXACT_TRIPLE_REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-reviewed-terrain-triple.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
# Reject baseline, pair, standalone and repacked ZIPs before preparation.
python3 - "$suite/../private_terrain_triple.json" "$1" <<'PY'
from hashlib import file_digest
import json
from pathlib import Path
import sys
with Path(sys.argv[2]).open('rb') as source:
    actual = file_digest(source, 'sha256').hexdigest()
if actual != json.loads(Path(sys.argv[1]).read_bytes())['rehearsalSha256']:
    raise SystemExit('Only the exact reviewed private triple rehearsal may run')
PY
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
node "$suite/run.mjs" "$root/fresh" "$2" --reviewed-terrain-triple-only
