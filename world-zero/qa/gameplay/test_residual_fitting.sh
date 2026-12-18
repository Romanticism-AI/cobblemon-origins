#!/usr/bin/env bash
# This wrapper can only stage+preflight, never start a server or accept EULA.
set -euo pipefail
[[ $# == 4 ]] || exit 64
code="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sha() { local out; out="$(sha256sum -- "$1")"; printf '%s' "${out%% *}"; }
base='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
candidate='cb2ca56b34235681b22f11176edc2873d94663cbe7c768f78c852d18e570517f'
[[ "$(sha "$1")" == "$base" && "$(sha "$2")" == "$candidate" ]]
python3 "$code/prepare.py" "$1" "$4" --server-jar "$3"
cp -- "$2" "$4/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip"
printf '{"archiveSha256":"%s","replacementSha256":"%s","scope":"residual-fitting-v1","off":true}\n' "$base" "$candidate" > "$4/Residual-Fitting-Private-Scope.json"
ORIGINS_PRIVATE_RESIDUAL_FITTING=1 ORIGINS_RESIDUAL_DRY=1 node "$code/run.mjs" "$4" "$4/not-a-native-receipt.json" --moltres-service-only
test ! -e "$4/eula.txt" && test ! -e "$4/not-a-native-receipt.json"
