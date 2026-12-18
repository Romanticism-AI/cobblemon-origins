#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_SIX_DRY EXACT_TEN_GEOMETRY ROOTED_FIREDRAIN_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-firedrain-native.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_firedrain.py" "$1" "$2" "$3" "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$4" --firedrain-walk-only
