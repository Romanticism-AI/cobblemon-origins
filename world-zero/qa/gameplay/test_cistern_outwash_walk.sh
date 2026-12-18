#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 PREPARED_EXACT_SIX_DRY_FIXTURE EXACT_CISTERN_OUTWASH_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-cistern-outwash.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_cistern_outwash.py" "$1" "$2" "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$3" --cistern-outwash-only
