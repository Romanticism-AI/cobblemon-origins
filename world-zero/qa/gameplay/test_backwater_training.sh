#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 7 || ( "$7" != --dry-only && "$7" != --accept-eula-for-this-fixture ) ]]; then
  echo "Usage: $0 SEALED_BASE TWELVE_TERRAIN BACKWATER_DRY TRAINING_OFF PINNED_JAR REPORT_JSON --dry-only|--accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
temp="$(mktemp -d -t origins-backwater-training.XXXXXXXX)"
trap 'rm -rf -- "$temp"' EXIT
python3 "$suite/stage_backwater_training.py" --base "$1" --terrain "$2" --draft "$3" --training "$4" --server-jar "$5" --root "$temp/fresh"
if [[ "$7" == --dry-only ]]; then
  ORIGINS_BACKWATER_TRAINING_DRY=1 node "$suite/run.mjs" "$temp/fresh" "$6" --fulgar-backwater-training-only
  test ! -e "$temp/fresh/eula.txt"
else
  env -u ORIGINS_BACKWATER_TRAINING_DRY ORIGINS_BACKWATER_TRAINING_EULA=fixture-approved \
    node "$suite/run.mjs" "$temp/fresh" "$6" --fulgar-backwater-training-only
fi
