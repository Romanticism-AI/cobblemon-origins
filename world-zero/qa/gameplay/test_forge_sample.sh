#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 && "$5" == '--accept-eula-for-this-fixture' ]] || exit 64
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d -t origins-forge-sample.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$s/../../continental/prepare_forge_shelf_qa.py" "$1" "$2"
python3 "$s/prepare.py" "$1" "$tmp/fresh" --server-jar "$4"
p="$tmp/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Forge-Sample-OFF.zip"
[[ ! -e "$p" ]]
cp -- "$2" "$p"
node "$s/run.mjs" "$tmp/fresh" "$3" --forge-sample-only
