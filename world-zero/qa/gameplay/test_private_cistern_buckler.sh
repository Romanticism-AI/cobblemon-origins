#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 && ( "$5" == --dry-stage || "$5" == --accept-eula-for-this-fixture ) ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
hash(){ sha256sum -- "$1"|cut -d' ' -f1; }
[[ $(hash "$1") == d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296 ]]
[[ $(hash "$2") == 001b7e2ebf9e96935fed8e8d86e29d9e606c391a8d68e0f64540dd948ca3d9b5 ]]
k=$(mktemp -d -t cistern-buckler.XXXXXXXX)
trap 'rm -rf -- "$k"' EXIT
python3 "$q/prepare.py" "$1" "$k/fresh" --server-jar "$4"
cp -- "$2" "$k/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Cistern-Buckler-OFF.zip"
ORIGINS_SIX_MOLTRES_NATIVE=1 ORIGINS_PRIVATE_CISTERN_BUCKLER=1 ORIGINS_SIX_MOLTRES_DRY=1 ORIGINS_MOLTRES_RESERVE_ONLY=0 ORIGINS_MOLTRES_MIGRATION_QUALIFICATION=0 \
  node "$q/run.mjs" "$k/fresh" "$3" --reviewed-six-native-geometry-only
test ! -e "$k/fresh/eula.txt"
[[ "$5" != --dry-stage ]] || exit 0
ORIGINS_SIX_MOLTRES_NATIVE=1 ORIGINS_PRIVATE_CISTERN_BUCKLER=1 ORIGINS_SIX_MOLTRES_DRY=0 ORIGINS_MOLTRES_RESERVE_ONLY=0 ORIGINS_MOLTRES_MIGRATION_QUALIFICATION=0 \
  node "$q/run.mjs" "$k/fresh" "$3" --reviewed-six-native-geometry-only
