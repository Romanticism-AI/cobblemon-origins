#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 6 || "$6" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_SIX_DRY EXACT_TEN_GEOMETRY EXACT_TEN_COMPOSITION EXACT_RAINWAKE_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-rainwake-native.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_rainwake.py" "$1" "$2" "$3" "$4" "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$5" --rainwake-walk-only
