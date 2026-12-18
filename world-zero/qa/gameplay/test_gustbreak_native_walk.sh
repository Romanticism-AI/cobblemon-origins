#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_SIX_DRY_FIXTURE EXACT_SIX_REHEARSAL EXACT_GUSTBREAK_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-gustbreak.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/stage_gustbreak_native.py" --dry "$1" --rehearsal "$2" --gustbreak "$3" --out "$root/fresh"
node "$suite/run.mjs" "$root/fresh" "$4" --gustbreak-moor-only
