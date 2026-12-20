#!/usr/bin/env bash
# Pure runtime/store tests only: no game launch, auth, mods or EULA.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
stage=$(mktemp -d -t origins-fishing-lease.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
if command -v javac >/dev/null; then
  compile=(javac --release 21)
else
  compile=(java -m jdk.compiler/com.sun.tools.javac.Main -source 21 -target 21)
fi
"${compile[@]}" -proc:none -Werror -Xlint:all -d "$stage" \
  "$here/../FrostpineBiteState.java" \
  "$here"/{MeltwaterReadyWindow,MeltwaterReadyWindowTest,F005ManagedHandoff,F005ManagedHandoffTest,ReelSettlement,ReelSettlementTest}.java \
  "$here"/store/{PrivateMeltwaterLeaseService,PrivateMeltwaterLeaseServiceTest,PrivateReelBurnStore}.java
if [[ $# -eq 1 && "$1" == --diagnose-clock-restart ]]; then
  java -Djava.io.tmpdir="$stage" -cp "$stage" origins.fishing.PrivateMeltwaterLeaseServiceTest "$1"
  exit
fi
if [[ $# -ne 0 ]]; then exit 64; fi
for check in MeltwaterReadyWindowTest PrivateMeltwaterLeaseServiceTest ReelSettlementTest F005ManagedHandoffTest; do
  java -Djava.io.tmpdir="$stage" -cp "$stage" "origins.fishing.$check"
done
