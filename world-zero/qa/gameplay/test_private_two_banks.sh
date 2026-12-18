#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 7 || "$7" != --accept-eula-for-this-fixture || -e "$5" || -L "$5" ]]; then
  echo "Usage: $0 EXACT_SIX_REHEARSAL ORIGINAL_RIMEFOLD SPLITREED COMBINED_OVERLAY NEW_REPORT PINNED_SERVER --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scratch="$(mktemp -d -t origins-native-two-banks.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
python3 "$suite/stage_private_two_banks.py" --archive "$1" --rimefold "$2" --splitreed "$3" --combined "$4" --server-jar "$6" --output "$scratch/fresh"
node "$suite/run.mjs" "$scratch/fresh" "$5" --rimefold-splitreed-two-bank-geometry-only
node --input-type=module - "$5" "$suite" <<'JS'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [doc,suite]=process.argv.slice(2)
const {requireTwoWalks}=await import(pathToFileURL(suite+'/private_two_banks.mjs'))
const r=JSON.parse(readFileSync(doc,'utf8'))
assert.equal(r.scope,'rimefold-splitreed-two-bank-geometry-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.cobblemonLoaded,false)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.checks.privateTwoBanks.entryGatesDisarmed,true)
requireTwoWalks(r.checks.privateTwoBanks)
JS
