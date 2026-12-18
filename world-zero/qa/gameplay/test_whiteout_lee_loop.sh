#!/usr/bin/env bash
# Exact private seven-part walk; no deployed terrain, role edits or pack enable.
set -euo pipefail
if [[ $# != 6 || "$6" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_STAGE33_ZIP EXACT_BAFFLE_ZIP EXACT_CIRQUE_PROOF REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-whiteout-lee-loop.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$5"
python3 -B - "$suite" "$2" "$3" "$root/fresh" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import json
import sys

suite, candidate, approach, fixture = map(Path, sys.argv[1:])
sys.path.insert(0, str(suite.parents[1]/'continental'))
from whiteout_lee_baffle import SOURCE, REGION, WORLD, OLD_REGION, APPROACH, RIDGE, LINTEL, exact, digest, read_region
from galespine_lee_spall import walk
if (fixture/'source.sha256').read_text().strip()!=SOURCE:
    raise SystemExit('unexpected exact Whiteout rehearsal')
exact(candidate,'2a269e4bff885957e2f3919dc442d1ab4f8a268570e460fb443379f06dc4654f')
signed=[tuple(p) for p in json.loads(exact(approach,APPROACH))['route'][-21:]]
target=fixture/WORLD/REGION
old=exact(target,OLD_REGION)
with ZipFile(candidate) as z:
    modified=z.read(REGION)
if digest(modified)!='2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8':
    raise SystemExit('unexpected exact Whiteout baffle region')
def local(raw):
    return {p:m for p,m in read_region(raw)[1].items() if -801<=p[0]<=-594 and -2410<=p[2]<=-2228}
base,with_baffle=local(old),local(modified)
branch=walk(base,RIDGE,LINTEL)
if signed[-1]!=RIDGE or len(branch)!=53 or walk(with_baffle,RIDGE,LINTEL)!=branch:
    raise SystemExit('exact exterior Whiteout route drifted')
rows=[(x,y,z,base[x,y-1,z]) for x,y,z in signed+branch[1:]]
with (fixture/'Whiteout-Lee-Baffle-Trail.json').open('x') as f:
    json.dump(rows,f)
with target.with_suffix('.stage').open('xb') as f:
    f.write(modified)
target.with_suffix('.stage').replace(target)
PY
node "$suite/run.mjs" "$root/fresh" "$4" --whiteout-lee-loop-only
python3 - "$4" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    report=json.load(f)
walk=report['checks']['whiteoutLeeLoop']
if not report['passes'] or not report['cleanStop'] or walk['forcedCorrections']!=0:
    raise SystemExit('Incomplete continuous Whiteout native receipt')
PY
