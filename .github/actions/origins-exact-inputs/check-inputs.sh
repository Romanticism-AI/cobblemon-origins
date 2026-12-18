#!/usr/bin/env bash
set -euo pipefail
[[ $# -eq 1 && ( "$1" == '--check-existing' || "$1" == '--require-ready' ) ]]
case "$ORIGINS_WANT_WET/$ORIGINS_FORCE_SOURCE" in true/true|true/false|false/true|false/false) ;; *) exit 64 ;; esac
d="$(realpath -m -- "$ORIGINS_INPUT_ROOT")"
temp="$(realpath -e -- "$RUNNER_TEMP")"
case "$d" in "$temp"/*) ;; *) echo "Input root is outside this isolated job" >&2; exit 64 ;; esac
base_missing=false
wet_missing=false
pin(){
    local what="$1" sha="$2" file="$3"
    if [[ -L "$file" || ( -e "$file" && ! -f "$file" ) ]]; then
        echo "Invalid fixture input type" >&2; exit 1
    elif [[ -f "$file" ]]; then
        printf '%s  %s\n' "$sha" "$file" | sha256sum --check
    elif [[ "$what" == base ]]; then
        base_missing=true
    else
        wet_missing=true
    fi
}
pin base 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$d/base/ORIGINS-Private-Rehearsal.zip"
if [[ "$ORIGINS_WANT_WET" == 'true' ]]; then
    pin wet a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa "$d/meltwater/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip"
    pin wet 7884ee21d048b3799b3512507abeb765de74beca15feac876d1ad79ef3cee040 "$d/meltwater/Lower-Meltwater-Marker-Hosted-OFF.zip"
    pin wet 87b3aede68e1293166d386321fd8e4b1a42a49b6e7f3cb70e2f1c3670b96add9 "$d/meltwater/reviewed-fixture.json"
fi
if [[ "$1" == '--require-ready' ]]; then
    [[ $base_missing == false && $wet_missing == false ]] || { echo "Missing exact test fixtures" >&2; exit 1; }
else
    rebuild=false
    if [[ $base_missing == true || $wet_missing == true || $ORIGINS_FORCE_SOURCE == true ]]; then rebuild=true; fi
    if [[ $ORIGINS_FORCE_SOURCE == true && $ORIGINS_WANT_WET == true ]]; then wet_missing=true; fi
    printf 'rebuild=%s\nwet=%s\n' "$rebuild" "$wet_missing" >> "$GITHUB_OUTPUT"
fi
