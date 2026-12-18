#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 PREPARED_EXACT_SIX_DRY_FIXTURE ORIGINAL_CISTERN_ZIP EXACT_SPILLWAY_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-split-spillway.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_cistern_split_spillway.py" "$1" "$2" "$3" "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$4" --cistern-split-spillway-only
