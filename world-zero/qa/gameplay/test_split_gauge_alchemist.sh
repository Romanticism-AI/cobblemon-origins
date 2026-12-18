#!/usr/bin/env bash
set -euo pipefail
[[ $# == 8 && ( "$8" == --dry-stage || "$8" == --accept-eula-for-this-fixture ) ]] || exit 64
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
pin(){ local got; got="$(sha256sum -- "$1")"; [[ "${got%% *}" == "$2" ]]; }
pin "$1" 55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453
pin "$2" 60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1
pin "$3" 516968dbb22f5bded893dfa7aafd62ab799e89f05cf93adf9c51132fc6d5bbee
[[ "$(basename -- "$6")" == origins-split-gauge-private-* && ! -e "$6" && ! -e "$7" ]]
pin "$5/Frostpine-Deadice-Fan-Trail.json" 9e4cce3377247e5245a6cca94ae444a9566c56c9ec0d80dd8a8837913fd68713
pin "$5/Whiteout-Lee-Baffle-Trail.json" d1871fa6d1ace27a78f40630510aad8b1c1e4ce71577ee5f8954d106d9eb20ea
pin "$5/Ashford-Shale-Bench-Proof.json" 8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e
tmp="$(mktemp -d -t origins-split-gauge-base.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 -B "$q/prepare.py" "$1" "$tmp/base" --server-jar "$4"
cp -- "$5/Frostpine-Deadice-Fan-Trail.json" "$5/Whiteout-Lee-Baffle-Trail.json" "$5/Ashford-Shale-Bench-Proof.json" "$tmp/base/"
python3 -B "$q/stage_gustbreak_native.py" --dry "$tmp/base" --rehearsal "$1" --gustbreak "$2" --out "$6"
cp -- "$3" "$6/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Split-Gauge-Alchemist-OFF.zip"
ORIGINS_PRIVATE_GAUGE_ALCHEMIST=1 ORIGINS_GUSTBREAK_DRY=1 node "$q/run.mjs" "$6" "$7" --gustbreak-moor-only
[[ ! -e "$6/eula.txt" ]]
[[ "$8" != --dry-stage ]] || exit 0
ORIGINS_PRIVATE_GAUGE_ALCHEMIST=1 ORIGINS_GUSTBREAK_DRY=0 node "$q/run.mjs" "$6" "$7" --gustbreak-moor-only
