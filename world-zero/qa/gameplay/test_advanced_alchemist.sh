#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 && "$4" == '--accept-eula-for-this-fixture' ]] || exit 64
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
seal="$(sha256sum -- "$1")"
[[ "${seal%% *}" == 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 ]]
tmp="$(mktemp -d -t origins-advanced-alchemist.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$s/prepare.py" "$1" "$tmp/fresh" --server-jar "$3"
node "$s/run.mjs" "$tmp/fresh" "$2" --advanced-alchemist-only
