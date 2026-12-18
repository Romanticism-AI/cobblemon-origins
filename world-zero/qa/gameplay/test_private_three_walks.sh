#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 9 || "$9" != --accept-eula-for-this-fixture || -e "$7" || -L "$7" ]]; then
  echo "Usage: $0 BASE ORIGINAL_RIMEFOLD SPLITREED DUAL KILNWARD TRIPLE NEW_REPORT PINNED_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scratch="$(mktemp -d -t origins-private-three-walks.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
python3 "$suite/stage_private_three_walks.py" --archive "$1" --rimefold "$2" --splitreed "$3" --dual "$4" --kilnward "$5" --triple "$6" --server-jar "$8" --output "$scratch/fresh"
node "$suite/run.mjs" "$scratch/fresh" "$7" --rimefold-splitreed-kilnward-geometry-only
node --input-type=module - "$7" "$suite" <<'JS'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [doc,suite]=process.argv.slice(2)
const {requireThreeWalks}=await import(pathToFileURL(suite+'/private_three_walks.mjs'))
const r=JSON.parse(readFileSync(doc,'utf8'))
assert.equal(r.scope,'rimefold-splitreed-kilnward-geometry-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.cobblemonLoaded,false)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.checks.privateThreeExpansions.entryGatesDisarmed,true)
requireThreeWalks(r.checks.privateThreeExpansions)
JS
