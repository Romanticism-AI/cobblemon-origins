#!/usr/bin/env bash
set -euo pipefail
[[ $# == 7 && ( "$7" == --dry-stage || "$7" == --accept-eula-for-this-fixture ) ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
pin(){ local sha; sha="$(sha256sum -- "$1")"; [[ "${sha%% *}" == "$2" ]]; }
pin "$1" 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
pin "$2" a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa
pin "$3" df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25
[[ "$(basename -- "$5")" == origins-cook-field-private-* && ! -e "$5" && ! -e "$6" ]]
python3 -B "$q/prepare.py" "$1" "$5" --server-jar "$4"
p="$5/ORIGINS-Private-Rehearsal/datapacks"
copy(){ [[ ! -e "$p/$2" ]]; cp -- "$1" "$p/$2"; }
copy "$2" ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip
copy "$3" ORIGINS-Private-Shore-Pith-Cook-OFF.zip
ORIGINS_PRIVATE_COOK_FIELD_PROVISION=1 ORIGINS_PRIVATE_COOK_FIELD_DRY=1 node "$q/run.mjs" "$5" "$6" --shore-cook-practice-only
[[ ! -e "$5/eula.txt" ]]
[[ "$7" != --dry-stage ]] || exit 0
ORIGINS_PRIVATE_COOK_FIELD_PROVISION=1 ORIGINS_PRIVATE_COOK_FIELD_DRY=0 node "$q/run.mjs" "$5" "$6" --shore-cook-practice-only
