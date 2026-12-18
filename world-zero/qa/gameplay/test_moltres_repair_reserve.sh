#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 && "$5" == --accept-eula-for-this-fixture ]] || exit 64
code="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source="$(sha256sum -- "$1")"
overlay="$(sha256sum -- "$2")"
[[ "${source%% *}" == 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 ]]
[[ "${overlay%% *}" == 264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd ]]
tmp="$(mktemp -d -t origins-moltres-native.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$code/prepare.py" "$1" "$tmp/fresh" --server-jar "$4"
cp -- "$2" "$tmp/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip"
ORIGINS_MOLTRES_RESERVE_ONLY=1 node "$code/run.mjs" "$tmp/fresh" "$3" --mixed-workshop-only
