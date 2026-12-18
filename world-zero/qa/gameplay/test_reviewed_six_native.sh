#!/usr/bin/env bash
# Only the one hash-pinned geometry regression. Never use a live save.
set -euo pipefail
if [[ $# != 9 || "$9" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_SIX_REHEARSAL EXACT_SIX_PROOF EXACT_TRIPLE HOSTED_865E WHITEOUT_APPROACH ASHFORD_PROOF REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
if [[ -e "$7" || -L "$7" ]]; then echo "Choose a new receipt path." >&2; exit 64; fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-reviewed-six-native.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/stage_reviewed_six_native.py" --candidate "$1" --proof "$2" --triple "$3" --hosted "$4" \
  --whiteout-approach "$5" --ashford-plan "$6" --server-jar "$8" --output "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$7" --reviewed-six-native-geometry-only
node --input-type=module - "$7" "$suite/reviewed_six_native.mjs" <<'JS'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const [, , path, helper]=process.argv
const {SIX,requireSixRouteReceipts}=await import(pathToFileURL(helper))
const r=JSON.parse(readFileSync(path,'utf8'))
assert.equal(r.sourceZipSha256,SIX)
assert.equal(r.scope,'reviewed-six-native-geometry-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.cobblemonLoaded,false)
const {frostpine,whiteout,ashford,entryGatesDisarmed,optionalPacksLoaded,samePlayerCrossedKingdoms}=r.checks.reviewedSixNative
assert.equal(entryGatesDisarmed,true)
assert.equal(optionalPacksLoaded,false)
assert.equal(samePlayerCrossedKingdoms,false)
requireSixRouteReceipts(frostpine,whiteout,ashford)
JS
