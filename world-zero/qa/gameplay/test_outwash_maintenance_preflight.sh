#!/usr/bin/env bash
# Offline only. Pass the pinned original/alternate and an unused result directory.
set -euo pipefail
if (($# != 5)); then
    echo "usage: $0 SIX_DRY ORIGINAL_OUTWASH OVERLAY SPLIT_SPILLWAY RESULT_DIR" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")" && pwd)
dry=$(realpath -- "$1")
candidate=$(realpath -- "$2")
overlay=$(realpath -- "$3")
alternate=$(realpath -- "$4")
result=$(realpath -m -- "$5")
mkdir -- "$result"
python "$root/stage_outwash_maintenance.py" "$dry" "$candidate" "$overlay" "$result/fresh"
env ORIGINS_OUTWASH_SURVEY_DRY=1 node "$root/run.mjs" "$result/fresh" "$result/unused.json" \
  --outwash-maintenance-survey-only > "$result/Dry-Positive.log"
world=ORIGINS-Private-Rehearsal
test ! -e "$result/fresh/eula.txt"
test ! -e "$result/fresh/logs"
cp -a -- "$result/fresh" "$result/negative-overlay"
printf wrong >> "$result/negative-overlay/$world/datapacks/ORIGINS-Outwash-Maintenance-Survey-OFF.zip"
cp -a -- "$result/fresh" "$result/negative-alternate"
unzip -p "$alternate" region/r.-2.1.mca > "$result/negative-alternate/$world/region/r.-2.1.mca"
negative() {
    local path=$1 log=$2 error=$3
    shift 3
    if env ORIGINS_OUTWASH_SURVEY_DRY=1 node "$root/run.mjs" "$result/$path" "$result/unexpected.json" "$@" > "$result/$log" 2>&1; then
        echo "expected refusal: $path" >&2
        exit 1
    fi
    grep -Fq -- "$error" "$result/$log"
    test ! -e "$result/$path/eula.txt"
    test ! -e "$result/$path/logs"
}
negative negative-overlay Wrong-Overlay.log 'exact Outwash Survey OFF overlay' --outwash-maintenance-survey-only
negative negative-alternate Wrong-Alternate.log 'exact native region region/r.-2.1.mca' --outwash-maintenance-survey-only
negative fresh Wrong-Ordinary-Mode.log 'exact Outwash Survey tread requires its own mode'
cat "$result/Dry-Positive.log"
