#!/usr/bin/env bash
# Stage an optional OFF add-on in a disposable Vanilla fixture, never the normal bundle.
set -euo pipefail
if [[ $# != 5 || "$5" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR ARRIVAL_PROOF --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-rogue-sidestep.XXXXXXXX)"
trap 'rm -rf "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
python3 "$suite/../../combat/private_rogue_sidestep.py" "$4" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Rogue-Sidestep-OFF.zip"
node "$suite/run.mjs" "$root/fresh" "$2" --rogue-sidestep-only
