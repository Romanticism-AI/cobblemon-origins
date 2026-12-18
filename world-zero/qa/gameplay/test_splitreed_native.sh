#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture || -e "$3" || -L "$3" ]]; then
  echo "Usage: $0 EXACT_REVIEWED_SIX_REHEARSAL EXACT_SPLITREED_REGION_OVERLAY NEW_REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scratch="$(mktemp -d -t origins-native-splitreed.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
python3 "$suite/stage_splitreed_native.py" --archive "$1" --overlay "$2" --output "$scratch/fresh" --server-jar "$4"
node "$suite/run.mjs" "$scratch/fresh" "$3" --splitreed-native-dry-loop-only
node --input-type=module - "$3" "$suite" <<'JS'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [doc,suite]=process.argv.slice(2)
const {requireSplitreedResult}=await import(pathToFileURL(suite+'/splitreed_native.mjs'))
const r=JSON.parse(readFileSync(doc,'utf8'))
assert.equal(r.scope,'splitreed-native-dry-loop-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.cobblemonLoaded,false)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.checks.splitreedNative.entryGatesDisarmed,true)
requireSplitreedResult(r.checks.splitreedNative)
JS
