#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture || -e "$2" || -L "$2" ]]; then
  echo "Usage: $0 EXACT_865E_REHEARSAL NEW_REPORT PINNED_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scratch="$(mktemp -d -t origins-stormlee-signed-roundtrip.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
python3 "$suite/stage_stormlee_exact_roundtrip.py" --archive "$1" --server-jar "$3" --output "$scratch/fresh"
node "$suite/run.mjs" "$scratch/fresh" "$2" --stormlee-rushwater-signed-roundtrip-only
node --input-type=module - "$2" "$suite" <<'JS'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [doc,suite]=process.argv.slice(2)
const {requireStormleeRoundTrip}=await import(pathToFileURL(suite+'/stormlee_exact_roundtrip.mjs'))
const r=JSON.parse(readFileSync(doc,'utf8'))
assert.equal(r.scope,'stormlee-rushwater-signed-roundtrip-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.cobblemonLoaded,false)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.checks.stormleeSignedRoundTrip.entryGatesDisarmed,true)
requireStormleeRoundTrip(r.checks.stormleeSignedRoundTrip)
JS
