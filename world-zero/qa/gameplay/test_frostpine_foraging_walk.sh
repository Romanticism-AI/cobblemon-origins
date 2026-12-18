#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 EXACT_HOSTED_REHEARSAL REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-frostpine-foraging.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
python3 "$suite/frostpine_foraging_walk_plan.py" "$1" "$root/fresh/Frostpine-Foraging-Plan.json"
node "$suite/run.mjs" "$root/fresh" "$2" --frostpine-foraging-walk-only
