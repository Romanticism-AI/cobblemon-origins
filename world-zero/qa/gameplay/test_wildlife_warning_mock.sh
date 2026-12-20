#!/usr/bin/env bash
# Generates only the pinned, inert Vanilla mock on a fresh local fixture.
set -euo pipefail
if [[ $# != 4 || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR_OR_DASH --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-wildlife-warning-mock.XXXXXXXX)"
trap 'rm -rf "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
PYTHONPATH="$suite/../../wildlife" python3 - "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-QA-Mock-Warning-OFF.zip" <<'PY'
from pathlib import Path
import sys
from test_wildlife_bridge import c, p, s, g, sha
from wildlife_bridge import build, export
export(build(c,p,s,g,sha,historical_replay=True),Path(sys.argv[1]))
PY
node "$suite/run.mjs" "$root/fresh" "$2" --wildlife-warning-mock-only
