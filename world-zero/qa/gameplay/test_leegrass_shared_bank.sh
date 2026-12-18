#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 8 || ( "$8" != --dry-stage && "$8" != --accept-eula-for-this-fixture ) ]]; then
  echo 'Usage: sealed-six.zip Leegrass-overlay.zip signed-plan.json exact-Stormfern.zip pinned-server.jar fresh-named-stage report.json --dry-stage|--accept-eula-for-this-fixture' >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$suite/stage_leegrass_shared_bank.py" "$1" "$2" "$3" "$4" "$5" "$6"
[[ ! -e "$6/eula.txt" && ! -e "$7" ]]
ORIGINS_PRIVATE_LEEGRASS_BANK=1 ORIGINS_LEEGRASS_DRY=1 node "$suite/run.mjs" "$6" "$7" --leegrass-walk-only
[[ "$8" != --dry-stage ]] || exit 0
ORIGINS_PRIVATE_LEEGRASS_BANK=1 ORIGINS_LEEGRASS_DRY=0 node "$suite/run.mjs" "$6" "$7" --leegrass-walk-only
