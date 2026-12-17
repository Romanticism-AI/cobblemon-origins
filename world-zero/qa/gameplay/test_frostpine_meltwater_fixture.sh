#!/usr/bin/env bash
set -euo pipefail
if [[ ( $# != 5 && $# != 6 ) || "$5" != '--accept-eula-for-this-fixture' || ( $# == 6 && "$6" != '--rod-baseline' ) ]]; then
  echo "Usage: $0 EXACT_REHEARSAL_ZIP REPORT_JSON PINNED_SERVER_JAR_OR_DASH REVIEWED_WET_FIXTURE_ZIP --accept-eula-for-this-fixture [--rod-baseline]" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-frostpine-wet.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
python3 - "$root/fresh" "$4" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
root, fixture=map(Path,sys.argv[1:])
if (root/'source.sha256').read_text().strip()!='edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf':
    raise SystemExit('Fixture requires the exact dry canonical rehearsal')
data=fixture.read_bytes()
if sha256(data).hexdigest()!='4f3541f9cb468ca03feddd251a1757272f251e5b03af0acbbf7b79733c3a5bdf':
    raise SystemExit('Fixture requires the reviewed five-cell water-only pack')
with (root/'ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip').open('xb') as f:
    f.write(data)
PY
mode='--frostpine-wet-fixture-only'
if [[ $# == 6 ]]; then mode='--frostpine-wet-rod-only'; fi
node "$suite/run.mjs" "$root/fresh" "$2" "$mode"
