#!/usr/bin/env bash
# Rebuild the immutable registry compatibility target, not current gameplay.
# No downloads, server process, login, installation or EULA action.
set -euo pipefail
[[ $# == 6 ]] || { echo "Usage: $0 GIT_CHECKOUT CURRENT_EXACT_EVIDENCE_ROOT CATALOG_JSON OFFICIAL_JAR JAVA21_BINARY NEW_WORK_DIRECTORY" >&2; exit 64; }
repo=$(realpath -e -- "$1")
evidence=$(realpath -e -- "$2")
catalog=$(realpath -e -- "$3")
jar=$(realpath -e -- "$4")
java=$(realpath -e -- "$5")
work=$(realpath -m -- "$6")
commit=7d15f876c3ca7def170b2006c03aad190f8af456
[[ $(GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" rev-parse "$commit^{tree}") == 3cbb0e0c6b5f7097c0f1fc3b57ddb47c11e1738e ]]
check() { printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
check 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2 "$catalog"
check e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb "$jar"
check 7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95 "$evidence/regions/ORIGINS-Continental-Geometry.zip"
python3 -c 'import sys,PIL; assert sys.version_info[:2]==(3,12) and PIL.__version__=="11.3.0"'
[[ -x "$java" && ! -e "$work" && ! -L "$work" ]]
mkdir -p -- "$work/source" "$work/tmp"
export LC_ALL=C.UTF-8 TZ=UTC TMPDIR="$work/tmp"
GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" archive "$commit" | tar xf - -C "$work/source"
(cd "$work/source" && python3 world-zero/build_private_runtime_trial.py \
  --landmarks "$evidence/landmarks" --neutral "$evidence/neutral" --dungeons "$evidence/dungeons" \
  --catalog "$catalog" --out "$work/runtime" --core "$evidence/articuno/ORIGINS-World-Zero-1.21.1.zip" \
  --java "$java" --server-jar "$jar" --evidence-root "$evidence" \
  --region-proof "$evidence/regions/Region-Preview-Verification.json")
check c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275 "$work/runtime/ORIGINS-Private-Canonical-Runtime.zip"
