#!/usr/bin/env bash
# Copy a verified archive, replace exactly one pinned Anvil region, and run
# only the opt-in geometry/Adventure-camera scenario. Never deploy the region.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_HOSTED_REHEARSAL EXACT_SPALL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-galespine-lee-spall.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
test "$(sha256sum -- "$1" | cut -d' ' -f1)" = 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
test "$(sha256sum -- "$2" | cut -d' ' -f1)" = c85a2313e388ae3788a37bfe8189ef6a4251fbc0af35c8ba4f41deb2e1b699a4
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
python3 - "$2" "$root/fresh" <<'PY'
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

package,world=map(Path,sys.argv[1:])
region='region/r.4.-2.mca'
receipt='Galespine-Lee-Spall-Evidence.json'
target=world/'ORIGINS-Private-Rehearsal'/region
if sha256(target.read_bytes()).hexdigest()!='929e9f99ae1a76097691300cab677863e0287d453b71cbb6cdbb4d967ced71f0':
    raise SystemExit('Unexpected reviewed baseline region')
with ZipFile(package) as z:
    if sorted(z.namelist())!=sorted([region,receipt]):
        raise SystemExit('Unexpected exact candidate contents')
    new=z.read(region)
    evidence=z.read(receipt)
report=json.loads(evidence)
if sha256(new).hexdigest()!='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a':
    raise SystemExit('Unexpected reviewed candidate region')
if report.get('candidate_region_sha256')!=sha256(new).hexdigest() or report.get('added_count')!=42:
    raise SystemExit('Candidate receipt disagrees')
tmp=target.with_suffix('.mca.stage')
with tmp.open('xb') as f:f.write(new)
tmp.replace(target)
with (world/receipt).open('xb') as f:f.write(evidence)
PY
node "$suite/run.mjs" "$root/fresh" "$3" --galespine-lee-spall-only
