#!/usr/bin/env bash
set -euo pipefail
[[ $# == 7 && "$7" == '--accept-eula-for-this-fixture' ]] || exit 64
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d -t origins-frostiron-training.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$s/../../continental/prepare_forge_shelf_qa.py" "$1" "$2"
expect(){ local hash; hash="$(sha256sum -- "$2")"; [[ "${hash%% *}" == "$1" ]]; }
expect ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832 "$3"
expect bba08d0befcfff7ab53fd2bb4dca42c7da9a6030a8404c77f2c61653a898cfc4 "$4"
python3 "$s/prepare.py" "$1" "$tmp/fresh" --server-jar "$6"
p="$tmp/fresh/ORIGINS-Private-Rehearsal/datapacks"
for n in Forge-Sample Forge-Training Frostiron-Training; do [[ ! -e "$p/ORIGINS-Private-$n-OFF.zip" ]]; done
cp -- "$2" "$p/ORIGINS-Private-Forge-Sample-OFF.zip"
cp -- "$3" "$p/ORIGINS-Private-Forge-Training-OFF.zip"
cp -- "$4" "$p/ORIGINS-Private-Frostiron-Training-OFF.zip"
node "$s/run.mjs" "$tmp/fresh" "$5" --frostiron-training-only
