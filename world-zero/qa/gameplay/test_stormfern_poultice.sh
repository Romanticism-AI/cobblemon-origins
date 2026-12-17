#!/usr/bin/env bash
# One private disposable Vanilla server and one real progression scenario.
set -euo pipefail
if [[ ( $# != 4 && $# != 5 ) || "$4" != '--accept-eula-for-this-fixture' || ( $# == 5 && "$5" != '--field-use' ) ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR_OR_DASH --accept-eula-for-this-fixture [--field-use]" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-stormfern-poultice.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
mode='--safe-poultice-only'
if [[ $# == 5 ]]; then mode='--poultice-use-only'; fi
node "$suite/run.mjs" "$root/fresh" "$2" "$mode"
