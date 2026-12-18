#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 7 || ( "$7" != --dry-only && "$7" != --accept-eula-for-this-fixture ) ]]; then
  echo "Usage: $0 SEALED_BASE TWELVE_TERRAIN WATERWORKS_PACK SURVEY_JSON PINNED_JAR OUTPUT_JSON --dry-only|--accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
temp="$(mktemp -d -t origins-waterworks.XXXXXXXX)"
trap 'rm -rf -- "$temp"' EXIT
python3 "$suite/stage_articuno_waterworks.py" --base "$1" --geometry "$2" --addon "$3" --report "$4" --server-jar "$5" --root "$temp/fresh"
if [[ "$7" == --dry-only ]]; then
  ORIGINS_WATERWORKS_DRY=1 node "$suite/run.mjs" "$temp/fresh" "$6" --articuno-waterworks-only
  test ! -e "$temp/fresh/eula.txt"
else
  env -u ORIGINS_WATERWORKS_DRY ORIGINS_WATERWORKS_EULA=fixture-approved \
    node "$suite/run.mjs" "$temp/fresh" "$6" --articuno-waterworks-only
fi
