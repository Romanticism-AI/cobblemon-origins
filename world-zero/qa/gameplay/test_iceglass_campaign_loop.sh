#!/usr/bin/env bash
# Exact private reviewed triple, no terrain rewrites or extra datapacks.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_TRIPLE_ZIP EXACT_ICEGLASS_PROOF REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-iceglass-campaign.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
python3 -B "$suite/iceglass_campaign_plan.py" "$1" "$2" "$root/fresh/Iceglass-Campaign-Plan.json"
node "$suite/run.mjs" "$root/fresh" "$3" --iceglass-campaign-only
python3 - "$3" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    r=json.load(f)
w=r['checks']['iceglassCampaign']
if not r['passes'] or not r['cleanStop'] or w['outward']['walkedEdges']!=127 or w['returned']['walkedEdges']!=141:
    raise SystemExit('Incomplete native Iceglass campaign loop')
PY
