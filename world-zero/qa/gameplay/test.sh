#!/usr/bin/env bash
# Run only against a fresh, securely validated rehearsal ZIP. Nothing is deployed.
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON [PINNED_OFFICIAL_SERVER_JAR]" >&2
  exit 64
fi
src="$1"
proof="$2"
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-vanilla-qa.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ $# == 3 ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$src" "$root/fresh" "${args[@]}"
node "$suite/run.mjs" "$root/fresh" "$proof"
