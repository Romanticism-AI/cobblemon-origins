#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 ]] || { echo 'Usage: prepare_rogue_l4_native.sh EXACT_865E EXACT_ROGUE_V2 OFFICIAL_JAR NEW_ROOT' >&2; exit 64; }
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
expect(){ local hash; hash="$(sha256sum -- "$2")"; [[ "${hash%% *}" == "$1" ]]; }
expect 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$1"
expect a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a "$2"
expect e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb "$3"
[[ ! -e "$4" ]]
python3 "$s/prepare.py" "$1" "$4" --server-jar "$3"
p="$4/ORIGINS-Private-Rehearsal/datapacks"
[[ ! -e "$p/ORIGINS-Private-Rogue-Sidestep-OFF.zip" && ! -e "$p/ORIGINS-Private-Rogue-L4-OFF.zip" ]]
cp -- "$2" "$p/ORIGINS-Private-Rogue-L4-OFF.zip"
ORIGINS_ROGUE_L4_PREFLIGHT=1 node "$s/run.mjs" "$4" "$4-preflight-report-UNUSED.json" --rogue-l4-only
[[ ! -e "$4/eula.txt" && ! -e "$4/logs" && ! -e "$4/ORIGINS-Private-Rehearsal/playerdata" ]]
