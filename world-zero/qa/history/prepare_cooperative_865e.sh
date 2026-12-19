#!/usr/bin/env bash
# Compile only the OFF companion packs for this historical cooperative lane.
set -euo pipefail
[[ $# == 2 ]] || exit 64
lane=$1
d=$(realpath -e -- "$2")
temp=$(realpath -e -- "$RUNNER_TEMP")
case "$d" in "$temp"/*) ;; *) echo "Historical fixture is outside this runner job" >&2; exit 64 ;; esac
base="$d/base/ORIGINS-Private-Rehearsal.zip"
printf '%s  %s\n' 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$base" | sha256sum -c -
if [[ "$lane" == fieldcraft ]]; then exit 0; fi
b="$d/source-rebuild/source/world-zero/build"
# Check the historical producer's actual output yet again before taking any
# companion source from that build. Never fill this from world-zero/build.
cmp "$base" "$b/private-rehearsal/ORIGINS-Private-Rehearsal.zip"
core="$b/articuno/ORIGINS-World-Zero-1.21.1.zip"
case "$lane" in
  world)
    f="$b/dungeons/fulgar"
    python3 world-zero/encounters/audit_fulgar_pack.py --mask "$b/continent/Continental-Masks.json.gz" \
      --job "$f/Fulgar-Runworks-L6-Sparse-Job.json" --proof "$f/Fulgar-Runworks-L6-Proof.json" \
      --runtime "$b/canonical-runtime" --core "$core" --server-jar "$d/server.jar" --out "$d/fulgar"
    l="$b/landmarks"
    python3 world-zero/continental/audit_whiteout_pair.py \
      --job "$l/Whiteout-Gate-Disjoint-Sparse-Job.json" --proof "$l/Whiteout-Gate-Disjoint-Proof.json" \
      --runtime "$b/canonical-runtime" --core "$core" --server-jar "$d/server.jar" --out "$d/whiteout"
    mkdir -- "$d/cinderline" "$d/reedglass-gangboard"
    f="$b/dungeons/cinderline"
    python3 world-zero/encounters/cinderline_lost_survey.py "$f/Cinderline-Quarry-L3-Sparse-Job.json" \
      "$f/Cinderline-Quarry-L3-Proof.json" "$d/cinderline/Cinderline-Lost-Return-OFF-v2.zip" \
      > "$d/cinderline/Geometry.json"
    f="$b/dungeons/reedglass"
    python3 world-zero/continental/reedglass_gangboard.py "$f/Reedglass-Sluice-L3-Sparse-Job.json" \
      "$f/Reedglass-Sluice-L3-Proof.json" "$base" "$d/reedglass-gangboard/Reedglass-Gangboard-OFF-v2.zip" \
      > "$d/reedglass-gangboard/Geometry.json"
    ;;
  systems)
    mkdir -- "$d/blackglass"
    python3 world-zero/moltres/audit_blackglass_alternate_lane.py --evidence-root "$b" \
      --rehearsal "$base" > "$d/blackglass/survey.json"
    python3 world-zero/moltres/blackglass_alias_candidate.py "$d/blackglass/ORIGINS-Blackglass-Alias-Candidate-OFF.zip" \
      --evidence-root "$b" --reviewed-survey "$d/blackglass/survey.json"
    ;;
  mobility)
    mkdir -- "$d/stormcut"
    f="$b/macro/fulgar-thunderhead"
    python3 world-zero/continental/thunderhead_handline.py "$f/storm_12.json" \
      "$f/Fulgar-Thunderhead-Approach-Proof.json" "$base" "$d/stormcut/Stormcut-Handline-OFF-v2.zip" \
      > "$d/stormcut/Geometry.json"
    ;;
  combat)
    mkdir -- "$d/priest" "$d/guard" "$d/hunter-talents"
    cp -- "$b/canonical-runtime/Canonical-Arrival-Proof.json" "$d/priest/"
    f="$b/hunts"
    python3 world-zero/combat/front_guard_talent_trial.py --proof "$f/Frostpine-Hollow-Proof.json" \
      --job "$f/Frostpine-Hollow-Sparse-Job.json" --out "$d/guard/Front-Guard-Talent-Trial-OFF.zip"
    python3 world-zero/combat/hunter_aim_talent_trial.py --proof "$f/Frostpine-Hollow-Proof.json" \
      --job "$f/Frostpine-Hollow-Sparse-Job.json" --out "$d/hunter-talents/Hunter-Aim-Talent-Trial-OFF.zip"
    ;;
  *) exit 64 ;;
esac
