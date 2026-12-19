#!/usr/bin/env bash
# Stage an optional OFF add-on in a disposable Vanilla fixture, never the normal bundle.
set -euo pipefail
if [[ ( $# != 5 && $# != 6 ) || "$5" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR ARRIVAL_PROOF --accept-eula-for-this-fixture [--frostpine-field]" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-rogue-sidestep.XXXXXXXX)"
trap 'rm -rf "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
opts=()
unset ORIGINS_ROGUE_FIELD_SIDESTEP
if [[ $# == 6 ]]; then
  test "$6" = --frostpine-field
  test "$(sha256sum -- "$1" | cut -d' ' -f1)" = 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
  export ORIGINS_ROGUE_FIELD_SIDESTEP=1
  opts+=(--frostpine-field)
fi
python3 "$suite/../../combat/private_rogue_sidestep.py" "$4" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Rogue-Sidestep-OFF.zip" "${opts[@]}"
node "$suite/run.mjs" "$root/fresh" "$2" --rogue-sidestep-only
