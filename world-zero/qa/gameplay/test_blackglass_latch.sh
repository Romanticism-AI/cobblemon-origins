#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture || -e "$3" || -L "$3" ]]; then
  echo "Usage: $0 EXACT_865E EXACT_HOIST_PROOF NEW_REPORT PINNED_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
scratch="$(mktemp -d -t origins-blackglass-latch.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
python3 "$suite/stage_blackglass_latch.py" --archive "$1" --proof "$2" --output "$scratch/fresh" --server-jar "$4"
node "$suite/run.mjs" "$scratch/fresh" "$3" --blackglass-hoist-l6-latch-only
node --input-type=module - "$3" "$suite" <<'JS'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const [doc,suite]=process.argv.slice(2)
const {requireBlackglassLatch}=await import(pathToFileURL(suite+'/blackglass_latch_trial.mjs'))
const r=JSON.parse(readFileSync(doc,'utf8'))
assert.equal(r.scope,'blackglass-hoist-l6-latch-only')
assert.equal(r.passes,true)
assert.equal(r.cleanStop,true)
assert.equal(r.cobblemonLoaded,false)
assert.equal(r.protocolDiagnostics.unexpectedPartialReads,0)
assert.equal(r.checks.blackglassLatch.entryGatesDisarmed,true)
const d=r.checks.blackglassLatch.preStopDrain
assert.ok(d.elapsedGameTicks>=120 && d.observedEmptySamples>=2)
assert.equal(d.finalEastChunkLoaded,false)
assert.equal(d.observedOfflineScoresUnchanged,true)
assert.equal(d.saveFlushIssued,false)
assert.equal(d.serverTickModeChanged,false)
requireBlackglassLatch(r.checks.blackglassLatch)
JS
