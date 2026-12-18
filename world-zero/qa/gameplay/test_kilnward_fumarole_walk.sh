#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 PREPARED_EXACT_SIX_DRY_FIXTURE EXACT_KILNWARD_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-kilnward.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_kilnward_fumarole.py" "$1" "$2" "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$3" --kilnward-fumarole-only
