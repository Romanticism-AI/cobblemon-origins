#!/usr/bin/env bash
# Only an exact, new, disposable Vanilla fixture; don't point this at a live save.
set -euo pipefail
if [[ $# != 6 || "$6" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 HOSTED_865E EXACT_TRIPLE OVERLAY_DIR REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
if [[ -e "$4" || -L "$4" ]]; then echo "Choose a new receipt path." >&2; exit 64; fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-five-overlay-play.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
PYTHONPATH="$suite:$suite/.." python3 - "$1" "$2" "$3" "$5" "$root/fresh" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
from preflight_private_overlay_set import OVERLAYS, PIN, digest, need, verify_rehearsals
from prepare import WORLD, prepare

hosted, candidate, overlays, jar, out = map(Path, sys.argv[1:])
sha, _, _ = verify_rehearsals(hosted, candidate)
need(sha == json.loads(PIN.read_bytes())['rehearsalSha256'], 'exact reviewed terrain triple required')
# Hold the verified bytes for staging and do not add packs to the input.
payloads = {}
for name, expected in OVERLAYS.items():
    raw = (overlays/name).read_bytes()
    need(sha256(raw).hexdigest()==expected, 'only reviewed exact optional overlay: '+name)
    payloads[name] = raw
prepare(candidate, out, jar)
need((out/'source.sha256').read_text().strip()==sha, 'candidate changed during staging')
aliases = {
    'Reedglass-Gangboard-OFF-v2.zip': 'ORIGINS-Reedglass-Gangboard-OFF.zip',
    'Stormcut-Handline-OFF-v2.zip': 'ORIGINS-Stormcut-Handline-OFF.zip',
    'Whiteout-Paired-Crosswind-OFF.zip': 'ORIGINS-Whiteout-Paired-Crosswind-OFF.zip',
    'Cinderline-Lost-Return-OFF-v2.zip': 'ORIGINS-Cinderline-Lost-Return-OFF.zip',
}
for name, raw in payloads.items():
    dest = out/WORLD/'datapacks'/aliases.get(name, name)
    with dest.open('xb') as f:
        f.write(raw)
    need(digest(dest)==OVERLAYS[name], 'overlay copy digest mismatch: '+name)
PY
node "$suite/run.mjs" "$root/fresh" "$4" --reviewed-five-overlay-play-only
