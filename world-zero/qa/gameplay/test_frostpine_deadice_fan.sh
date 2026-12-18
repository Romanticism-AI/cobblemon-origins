#!/usr/bin/env bash
# Exact bounded terrain override, disposable loopback fixture, no deployment.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_HOSTED_REHEARSAL EXACT_DEADICE_FAN_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-frostpine-deadice.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
python3 -B - "$suite" "$2" "$root/fresh" <<'PY'
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

suite, package, fixture = map(Path, sys.argv[1:])
sys.path.insert(0, str(suite.parents[1] / 'continental'))
from frostpine_deadice_fan import HOSTED, REGION, WORLD, WEST, EAST, read_region, trace
if (fixture/'source.sha256').read_text().strip() != HOSTED:
    raise SystemExit('unexpected exact hosted rehearsal')
if sha256(package.read_bytes()).hexdigest() != '3b069dac20b037bf0c33413fce08f3aee24c6e72acb5991af63a77ca3e3840c8':
    raise SystemExit('unexpected exact Dead-ice Fan package')
target = fixture / WORLD / REGION
if sha256(target.read_bytes()).hexdigest() != '38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40':
    raise SystemExit('unexpected base region')
with ZipFile(package) as z:
    raw = z.read(REGION)
if sha256(raw).hexdigest() != '54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71':
    raise SystemExit('unexpected candidate region')
_, blocks = read_region(raw, spruce=True)
plan = [[(x,y,z,blocks[x,y-1,z]) for x,z,y in trace(p)] for p in (WEST,EAST)]
with (fixture/'Frostpine-Deadice-Fan-Trail.json').open('x') as f:
    json.dump(plan,f)
with target.with_suffix('.stage').open('xb') as f:
    f.write(raw)
target.with_suffix('.stage').replace(target)
PY
node "$suite/run.mjs" "$root/fresh" "$3" --frostpine-deadice-only
python3 - "$3" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    report=json.load(f)
walk=report['checks']['frostpineDeadice']
if not report.get('cleanStop') or walk['outward']['walkedEdges']!=94 or walk['returned']['walkedEdges']!=145:
    raise SystemExit('Incomplete exact Dead-ice Fan native receipt')
PY
