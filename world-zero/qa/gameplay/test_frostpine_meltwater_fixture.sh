#!/usr/bin/env bash
set -euo pipefail
marker=""
if [[ $# == 7 && "$6" == '--surface-marker' ]]; then
  marker="$7"
  set -- "$1" "$2" "$3" "$4" "$5"
fi
if [[ ( $# != 5 && $# != 6 ) || "$5" != '--accept-eula-for-this-fixture' || ( $# == 6 && "$6" != '--rod-baseline' && "$6" != '--natural-bite' ) ]]; then
  echo "Usage: $0 EXACT_REHEARSAL_ZIP REPORT_JSON PINNED_SERVER_JAR_OR_DASH REVIEWED_WET_FIXTURE_ZIP --accept-eula-for-this-fixture [--rod-baseline|--natural-bite|--surface-marker MARKER_ZIP]" >&2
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
reviewed_pairs={
    'edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf': '4f3541f9cb468ca03feddd251a1757272f251e5b03af0acbbf7b79733c3a5bdf',
    '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6': 'a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa',
}
expected=reviewed_pairs.get((root/'source.sha256').read_text().strip())
if not expected:
    raise SystemExit('Fixture requires an exact reviewed dry canonical rehearsal')
data=fixture.read_bytes()
if sha256(data).hexdigest()!=expected:
    raise SystemExit('Fixture requires the reviewed five-cell water-only pack paired with this rehearsal')
with (root/'ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip').open('xb') as f:
    f.write(data)
PY
mode='--frostpine-wet-fixture-only'
if [[ "${6:-}" == '--rod-baseline' ]]; then mode='--frostpine-wet-rod-only'; fi
if [[ "${6:-}" == '--natural-bite' ]]; then mode='--frostpine-wet-bite-only'; fi
if [[ -n "${marker:-}" ]]; then
  python3 - "$root/fresh" "$marker" <<'PYMARKER'
from hashlib import sha256
from pathlib import Path
import sys
root, marker=map(Path, sys.argv[1:])
if (root/'source.sha256').read_text().strip()!='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6':
    raise SystemExit('Surface marker requires its exact reviewed hosted archive')
data=marker.read_bytes()
if sha256(data).hexdigest()!='7884ee21d048b3799b3512507abeb765de74beca15feac876d1ad79ef3cee040':
    raise SystemExit('Surface marker requires the exact reviewed OFF package')
with (root/'ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Lower-Meltwater-Marker-Hosted-OFF.zip').open('xb') as stream:
    stream.write(data)
PYMARKER
  mode='--frostpine-wet-marker-only'
fi
node "$suite/run.mjs" "$root/fresh" "$2" "$mode"
