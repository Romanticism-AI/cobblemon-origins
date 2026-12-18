#!/usr/bin/env bash
set -euo pipefail
[[ $# == 6 && "$6" == '--accept-eula-for-this-fixture' ]] || exit 64
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d -t origins-shore-pith.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
expect() { local sha; sha="$(sha256sum -- "$2")"; [[ "${sha%% *}" == "$1" ]]; }
expect 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$1"
expect a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa "$2"
expect 46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18 "$3"
python3 "$s/prepare.py" "$1" "$tmp/fresh" --server-jar "$5"
p="$tmp/fresh/ORIGINS-Private-Rehearsal/datapacks"
[[ ! -e "$p/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip" && ! -e "$p/ORIGINS-Private-Shore-Pith-Cook-OFF.zip" ]]
cp -- "$2" "$p/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip"
cp -- "$3" "$p/ORIGINS-Private-Shore-Pith-Cook-OFF.zip"
node "$s/run.mjs" "$tmp/fresh" "$4" --shore-cook-practice-only
