#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_VANILLA_ZIP REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-obstructed-pads.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
node "$suite/run.mjs" "$root/fresh" "$2" --all-sanctuary-obstructions-only
