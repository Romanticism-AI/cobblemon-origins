#!/usr/bin/env bash
# Approved fixture copy only, no changes to the original archive or deployment.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 REHEARSAL_ZIP PRIVATE_CINDERLINE_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-cinderline-lost.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
destination="$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Cinderline-Lost-Return-OFF.zip"
test ! -e "$destination"
cp -- "$2" "$destination"
node "$suite/run.mjs" "$root/fresh" "$3" --cinderline-lost-survey-only
