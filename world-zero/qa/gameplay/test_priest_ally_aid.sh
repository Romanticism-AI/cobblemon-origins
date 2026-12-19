#!/usr/bin/env bash
# Isolated vanilla exercise. The optional aid pack is never in the normal bundle.
set -euo pipefail
if [[ ( $# != 5 && $# != 6 ) || "$5" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR ARRIVAL_PROOF --accept-eula-for-this-fixture [--frostpine-field]" >&2
  exit 64
fi
args=()
export ORIGINS_QA_PRIEST_FIELD=0
if [[ $# = 6 ]]; then
  [[ "$6" = --frostpine-field ]] || exit 64
  args+=(--frostpine-field)
  export ORIGINS_QA_PRIEST_FIELD=1
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-priest-ally-aid.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
python3 "$suite/../../combat/private_priest_aid.py" "$4" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Priest-Aid-OFF.zip" "${args[@]}"
node "$suite/run.mjs" "$root/fresh" "$2" --priest-ally-aid-only
