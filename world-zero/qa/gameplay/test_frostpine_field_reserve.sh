#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 && "$5" == '--accept-eula-for-this-fixture' ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
hash(){ sha256sum -- "$1"|cut -d' ' -f1; }
[[ $(hash "$1") == 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 ]]
[[ $(hash "$2") == c642ae7ec78269dc4a3ef712604e01ee8f66ed43ccfa25f5fea1d627edc2e7b8 ]]
k=$(mktemp -d -t frostpine-reserve.XXXXXXXX)
trap 'rm -rf -- "$k"' EXIT
python3 "$q/prepare.py" "$1" "$k/fresh" --server-jar "$4"
pack="$k/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Frostpine-Field-Reserve-OFF.zip"
[[ ! -e "$pack" ]]
cp -- "$2" "$pack"
node "$q/run.mjs" "$k/fresh" "$3" --frostpine-field-reserve-only
