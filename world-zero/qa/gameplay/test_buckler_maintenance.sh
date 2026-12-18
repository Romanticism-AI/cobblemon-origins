#!/usr/bin/env bash
set -euo pipefail
[[ $# == 7 && ( "$7" == --dry-stage || "$7" == --accept-eula-for-this-fixture ) ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
hash(){ sha256sum -- "$1"|cut -d' ' -f1; }
[[ $(hash "$1") == d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296 ]]
[[ $(hash "$2") == 001b7e2ebf9e96935fed8e8d86e29d9e606c391a8d68e0f64540dd948ca3d9b5 ]]
[[ $(hash "$3") == f43d6592f868ec73662c2e67dba47d52f224df1a9ab354dac26421f27672671f ]]
[[ "$(basename -- "$5")" == origins-buckler-maintenance-private-* && ! -e "$5" && ! -e "$6" ]]
python3 "$q/prepare.py" "$1" "$5" --server-jar "$4"
cp -- "$2" "$5/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Cistern-Buckler-OFF.zip"
cp -- "$3" "$5/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Buckler-Maintenance-OFF.zip"
export ORIGINS_SIX_MOLTRES_NATIVE=1 ORIGINS_PRIVATE_CISTERN_BUCKLER=1 ORIGINS_BUCKLER_PROJECTILE_PROOF=1 ORIGINS_PRIVATE_BUCKLER_MAINTENANCE=1
ORIGINS_SIX_MOLTRES_DRY=1 node "$q/run.mjs" "$5" "$6" --reviewed-six-native-geometry-only
[[ ! -e "$5/eula.txt" && "$7" != --dry-stage ]] || exit 0
ORIGINS_SIX_MOLTRES_DRY=0 node "$q/run.mjs" "$5" "$6" --reviewed-six-native-geometry-only
