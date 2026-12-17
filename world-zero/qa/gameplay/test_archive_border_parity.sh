#!/usr/bin/env bash
# Deliberately private opt-in: the shared runner accepts EULA in this fresh fixture only.
set -euo pipefail
if [[ $# != 4 || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR_OR_DASH --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-archive-border-parity.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
node "$suite/run.mjs" "$root/fresh" "$2" --archive-border-parity-only
