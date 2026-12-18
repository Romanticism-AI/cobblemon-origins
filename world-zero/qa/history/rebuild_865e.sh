#!/usr/bin/env bash
# Historical source rebuild only. No downloads, deployment, or game lifecycle.
set -euo pipefail
[[ $# == 5 ]] || {
  echo "Usage: $0 GIT_CHECKOUT CATALOG_JSON OFFICIAL_JAR JAVA21_BINARY NEW_WORK_DIRECTORY" >&2
  exit 64
}
repo=$(realpath -e -- "$1")
catalog=$(realpath -e -- "$2")
jar=$(realpath -e -- "$3")
java=$(realpath -e -- "$4")
work=$(realpath -m -- "$5")
self=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
commit=271c5ad822d89e2ed30ffc4ed144683cc93a6456
[[ $(GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" rev-parse "$commit^{tree}") == 8c9ba51c8f4df618c1e0045f36c8a6bc89879636 ]]
[[ $(sha256sum "$catalog"|cut -d' ' -f1) == 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2 ]]
[[ $(sha256sum "$jar"|cut -d' ' -f1) == e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb ]]
python3 -c 'import sys,PIL; assert sys.version_info[:2]==(3,12) and PIL.__version__=="11.3.0"'
[[ -x "$java" && ! -e "$work" && ! -L "$work" ]]
mkdir -- "$work"
mkdir "$work/source" "$work/tmp"
export LC_ALL=C.UTF-8 TZ=UTC TMPDIR="$work/tmp"
GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" archive "$commit" | tar xf - -C "$work/source"
bash "$self/build_865e_producers.sh" "$work/source" "$catalog" "$jar" "$java" 2>&1 | tee "$work/build.log"
built="$work/source/world-zero/build/private-rehearsal/ORIGINS-Private-Rehearsal.zip"
printf '%s  %s\n' 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$built" | sha256sum -c -
fresh=$(mktemp -d -- "$work/tmp/doctor.XXXXXXXX")
trap 'rm -rf -- "$fresh"' EXIT
python3 -m zipfile -e "$built" "$fresh"
cp "$fresh/server.properties.example" "$fresh/server.properties"
cp "$fresh/whitelist.json.example" "$fresh/whitelist.json"
python3 "$work/source/world-zero/qa/rehearsal_doctor.py" "$fresh" | tee "$work/historical-doctor.json"
test ! -e "$fresh/eula.txt"
