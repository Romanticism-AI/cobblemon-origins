#!/usr/bin/env bash
# Exact untouched world geometry; one disposable loopback fixture.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_STAGE33_ZIP EXACT_THUNDERHEAD_PROOF REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-thunderhead-campaign.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
python3 -B "$suite/thunderhead_campaign_plan.py" "$1" "$2" "$root/fresh/Thunderhead-Campaign-Plan.json"
node "$suite/run.mjs" "$root/fresh" "$3" --thunderhead-campaign-only
python3 - "$3" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    r=json.load(f)
w=r['checks']['thunderheadCampaign']
if not r['passes'] or not r['cleanStop'] or w['outward']['walkedEdges']!=124 or w['returned']['walkedEdges']!=150:
    raise SystemExit('Incomplete native Thunderhead campaign loop')
PY
