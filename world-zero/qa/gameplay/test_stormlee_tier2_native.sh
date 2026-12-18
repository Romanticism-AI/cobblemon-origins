#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || ( "$5" != --dry-only && "$5" != --accept-eula-for-this-fixture ) ]]; then
  echo "Usage: $0 SEALED_REHEARSAL ISSUER_OFF PINNED_JAR OUTPUT_JSON --dry-only|--accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
work="$(mktemp -d -t origins-rootweave-issuance.XXXXXXXX)"
trap 'rm -rf -- "$work"' EXIT
python3 "$suite/stage_stormlee_tier2.py" --base "$1" --issuer "$2" --server-jar "$3" --root "$work/fresh"
if [[ "$5" == --dry-only ]]; then
  ORIGINS_STORMLEE_TIER2_DRY=1 node "$suite/run.mjs" "$work/fresh" "$4" --stormlee-tier2-issuance-only
  test ! -e "$work/fresh/eula.txt"
else
  env -u ORIGINS_STORMLEE_TIER2_DRY ORIGINS_STORMLEE_TIER2_EULA=fixture-approved \
    node "$suite/run.mjs" "$work/fresh" "$4" --stormlee-tier2-issuance-only
fi
