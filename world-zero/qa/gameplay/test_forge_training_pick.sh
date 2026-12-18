#!/usr/bin/env bash
set -euo pipefail
[[ $# == 6 && "$6" == '--accept-eula-for-this-fixture' ]] || exit 64
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d -t origins-forge-training.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$s/../../continental/prepare_forge_shelf_qa.py" "$1" "$2"
seal="$(sha256sum -- "$3")"
[[ "${seal%% *}" == ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832 ]]
python3 "$s/prepare.py" "$1" "$tmp/fresh" --server-jar "$5"
p="$tmp/fresh/ORIGINS-Private-Rehearsal/datapacks"
[[ ! -e "$p/ORIGINS-Private-Forge-Sample-OFF.zip" && ! -e "$p/ORIGINS-Private-Forge-Training-OFF.zip" ]]
cp -- "$2" "$p/ORIGINS-Private-Forge-Sample-OFF.zip"
cp -- "$3" "$p/ORIGINS-Private-Forge-Training-OFF.zip"
node "$s/run.mjs" "$tmp/fresh" "$4" --forge-training-only
