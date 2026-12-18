#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || ( "$4" != --dry-stage && "$4" != --accept-eula-for-this-fixture ) ]]; then
  echo "Usage: $0 EXACT_COMBINED_REHEARSAL NEW_REPORT_JSON PINNED_SERVER_JAR --dry-stage|--accept-eula-for-this-fixture" >&2
  exit 64
fi
[[ ! -e "$2" && ! -L "$2" ]]
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d -t origins-six-moltres.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
read -r pin _ < <(sha256sum -- "$1")
[[ "$pin" == d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296 ]]
python3 "$suite/prepare.py" "$1" "$tmp/fresh" --server-jar "$3"
ORIGINS_SIX_MOLTRES_NATIVE=1 ORIGINS_SIX_MOLTRES_DRY=1 node "$suite/run.mjs" "$tmp/fresh" "$2" --reviewed-six-native-geometry-only
[[ ! -e "$tmp/fresh/eula.txt" ]]
if [[ "$4" == --dry-stage ]]; then exit 0; fi
ORIGINS_SIX_MOLTRES_NATIVE=1 ORIGINS_SIX_MOLTRES_DRY=0 node "$suite/run.mjs" "$tmp/fresh" "$2" --reviewed-six-native-geometry-only
node --input-type=module - "$2" <<'JS'
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const r=JSON.parse(readFileSync(process.argv[2],'utf8'));
assert.equal(r.scope,'reviewed-six-moltres-repair-reserve-only');
assert.equal(r.sourceZipSha256,'d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296');
assert.equal(r.passes,true);
assert.equal(r.cleanStop,true);
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0);
assert.equal(r.checks.moltresRepairReserve.realPickAtDeniedWear,1);
assert.equal(r.checks.moltresRepairReserve.postRepair.owrh_uses3,11);
JS
