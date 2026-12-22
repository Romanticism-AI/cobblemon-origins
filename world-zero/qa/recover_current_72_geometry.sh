#!/usr/bin/env bash
# Geometry-only reproducible replay after volatile scratch loss. Never executes a server,
# fetches credentials, creates a staged save, or wires runtime.
set -euo pipefail
if [[ $# != 5 || ($5 != stage33 && $5 != 72) ]]; then
  echo 'usage: recover_current_72_geometry.sh RETAINED_V3.zip MASK.json.gz CATALOG.json NEW_OUT_DIR stage33|72' >&2
  exit 2
fi
V=$(realpath -e "$1"); M=$(realpath -e "$2"); C=$(realpath -e "$3"); L=$(realpath -m "$4"); scope=$5
cd "$(dirname "$0")/../.."
mkdir "$L"
W=world-zero; P=python3
export PYTHONPATH="$PWD/$W:$PWD/$W/platform:$PWD/$W/continental:$PWD/$W/qa:$PWD/$W/economy:$PWD/$W/moltres:$PWD/$W/wildlife:$PWD/$W/articuno:$PWD/$W/zapdos"
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
need(){ check "$2" "$L/$1.zip"; }
run(){ local name=$1 hash=$2 source=$3; shift 3; echo "NOW $name"; "$P" -B "$W/$source" "$@" >"$L/$name.json"; need "$name" "$hash"; }
check f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a "$V"
check 6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658 "$M"
check 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2 "$C"
run v3-nook-seven 9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b qa/recover_v3_nook_geometry.py "$V" "$L/v3-nook-seven.zip"
run leegrass-physical a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301 continental/leegrass_final_meadow.py "$L/v3-nook-seven.zip" "$M" "$L/leegrass-physical.zip" "$L/leegrass-codec.zip"
run split-weir eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c moltres/split_weir_final_silt_verge_cook_v2.py "$L/v3-nook-seven.zip" "$M" "$C" "$L/split-weir.zip" "$L/split-weir-codec.zip"
run physical-starters 02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7 qa/compose_physical_starter_habitats.py "$L/v3-nook-seven.zip" "$L/leegrass-physical.zip" "$L/split-weir.zip" "$L/physical-starters.zip"
run quarry 9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc moltres/quarry_drifts_final_warm_lee_v3.py "$L/physical-starters.zip" "$M" "$C" "$L/quarry.zip" "$L/quarry-codec.zip"
run bagon 02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979 moltres/kilnward_final_bagon_rise_v3.py "$L/quarry.zip" "$M" "$C" "$L/bagon.zip" "$L/bagon-codec.zip"
run seep 9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc continental/whiteout_final_frozen_seep_v2.py "$L/bagon.zip" "$M" "$C" "$L/seep.zip" "$L/seep-codec.zip"
run terrace 264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d continental/fulgar_final_training_terrace.py "$L/seep.zip" "$M" "$C" "$L/terrace.zip" "$L/terrace-codec.zip"
run commercial 31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9 economy/author_current_commercial_shelf.py "$L/terrace.zip" "$L/commercial.zip" "$L/commercial-proof.json"
run blackglass 1c77236516106a3e133dcaeb1b2d43532e69c120d937e58e17c4d63cbabb10c4 economy/author_blackglass_physical_hosts.py "$L/commercial.zip" "$L/blackglass.zip" "$L/blackglass-proof.json"
run gather 9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a economy/author_stormfern_physical_hosts.py "$L/blackglass.zip" "$L/gather.zip" "$L/gather-proof.json"
run stormbird bf3098f07afcc9bbb907220af7b1f77bb073725096a6c1583677c28da2b02b4c continental/stormlee_stormbird_monument_v3.py "$L/commercial.zip" "$M" "$L/stormbird.zip" "$L/stormbird-codec.zip"
run stormbird-context 57983821226b464980baa80af97886327d7f9cf308b37cc00ebd014dc989351e continental/stormlee_stormbird_context_v4.py "$L/stormbird.zip" "$M" "$L/stormbird-context.zip" "$L/stormbird-context-codec.zip"
run flamebird b4b96dfab951287ed2c6e4c68cd1a9d0e243102967c6bafe33b51ac81813e35b continental/emberwell_flamebird_monument_v2.py "$L/stormbird-context.zip" "$M" "$L/flamebird.zip" "$L/flamebird-codec.zip"
run rimebird 4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8 continental/stillwing_rimebird_monument_v2.py "$L/flamebird.zip" "$M" "$L/rimebird.zip" "$L/rimebird-codec.zip"
run starter 056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af continental/three_realm_starter_hunt_acreage.py "$L/rimebird.zip" "$M" "$C" "$L/starter.zip" "$L/starter-codec.zip"
run acreage c2cf4ef840e5237a5b2b1c259c78d7635363b51a285a9329c5924042c03203dc qa/compose_sanctuary_gathering_review.py "$L/commercial.zip" "$L/starter.zip" "$L/gather.zip" "$L/acreage.zip" --acreage
run envelope ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787 continental/emberthorn_southeast_envelope.py "$L/acreage.zip" "$M" "$L/envelope.zip" "$L/envelope-codec.zip"
run meltwater 8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994 economy/author_meltwater_physical_sources.py "$L/gather.zip" "$L/meltwater.zip" "$L/meltwater-proof.json"
run wet-envelope ff1045fb959a24defacbd2a8f0eecdb484b4aef0d8f0f9dc5e8ac326edb124a4 qa/compose_envelope_meltwater_review.py "$L/gather.zip" "$L/envelope.zip" "$L/meltwater.zip" "$L/wet-envelope.zip"
run mid 6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44 continental/three_realm_mid_hunt_landforms.py "$L/envelope.zip" "$M" "$C" "$L/mid.zip" "$L/mid-codec.zip"
run wet-mid e5058df14d43bfac22fe8a80359e12ae334547c23943db8b54af2d1c97027364 qa/compose_wet_mid_hunts_review.py "$L/envelope.zip" "$L/wet-envelope.zip" "$L/mid.zip" "$L/wet-mid.zip"
run late 3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0 continental/three_realm_late_hunt_terraces.py "$L/mid.zip" "$C" "$L/late.zip" "$L/late-codec.zip"
run wet-stage33 cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e qa/compose_wet_late_hunts_review.py "$L/mid.zip" "$L/wet-mid.zip" "$L/late.zip" "$L/wet-stage33.zip"
[[ $scope == stage33 ]] && exit 0
run dike 613659cac24bfb29fca4ce9f4bb6f4a657c3262ef5c1d9a634e54e83378a2861 continental/embercrust_basalt_dike.py "$L/late.zip" "$L/dike.zip" "$L/dike-codec.zip"
run dike-weathered 40aa6f0c74f862fc140764db1f1c6b3a636c8398a0af2eff63b093b89c39efe0 continental/embercrust_basalt_dike_weathered.py "$L/dike.zip" "$L/dike-weathered.zip" "$L/dike-weathered-codec.zip"
run capacity 4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d continental/two_realm_mid_hunt_capacity.py "$L/dike-weathered.zip" "$C" "$L/capacity.zip" "$L/capacity-codec.zip"
run wet-capacity 050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a qa/compose_wet_capacity_review.py "$L/late.zip" "$L/wet-stage33.zip" "$L/capacity.zip" "$L/wet-capacity.zip"
run fans c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a continental/cinderline_fulgar_hunt_fans.py "$L/capacity.zip" "$M" "$C" "$L/fans.zip" "$L/fans-codec.zip"
run wet-fans 68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a qa/compose_wet_hunt_fans_review.py "$L/capacity.zip" "$L/wet-capacity.zip" "$L/fans.zip" "$L/wet-fans.zip"
run arch fb52b37d5b21b121152659f6c3cf43ba709c641b93fd59542c7dbb0523245c61 continental/cinderline_sorting_arch.py "$L/fans.zip" "$L/arch.zip" "$L/arch-codec.zip"
run wet-arch 299b147cc79ccc688ad8a3191629c80b9e25c311483c7774561cff343fccd402 qa/compose_wet_sorting_arch_review.py "$L/fans.zip" "$L/wet-fans.zip" "$L/arch.zip" "$L/wet-arch.zip"
run arch-weathered aef4e56268c8f4f69efea344d9f6562f51b7ef74510653d90a05e51145749bdf continental/cinderline_sorting_arch_weathered.py "$L/arch.zip" "$L/arch-weathered.zip" "$L/arch-weathered-codec.zip"
run arch-masonry 02acea13379500fa410723395612c7a6c5821934a539be1f0ff545863c0bc164 continental/cinderline_sorting_arch_masonry.py "$L/arch-weathered.zip" "$L/arch-masonry.zip" "$L/arch-masonry-codec.zip"
run windwatch d74cc9b7a4d3c887e4f405fd212c48881b62ce4e683fb1dcc8ea68a105df01b9 continental/fulgar_windwatch_dial.py "$L/arch-masonry.zip" "$L/windwatch.zip" "$L/windwatch-codec.zip"
run windwatch-weathered 08a47654bb63699debce617d0a4af98f7221d3bc0a919d3f983239a31cf49310 continental/fulgar_windwatch_dial_weathered.py "$L/windwatch.zip" "$L/windwatch-weathered.zip" "$L/windwatch-weathered-codec.zip"
run moraine 97956364de151b92baf91f6f20320037b8b2b6fa3756aa96215650f7de36a318 continental/moraine_snowmelt_fan.py "$L/windwatch-weathered.zip" "$M" "$C" "$L/moraine.zip" "$L/moraine-codec.zip"
run articuno-late 7d4ba033750fbd9d198822331eadbead54bad024e8c07849b6ac8548d8784756 continental/articuno_late_hunt_capacity.py "$L/moraine.zip" "$C" "$L/articuno-late.zip" "$L/articuno-late-codec.zip"
run wet72 6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba qa/compose_wet_seventy_two_review.py "$L/arch.zip" "$L/wet-arch.zip" "$L/articuno-late.zip" "$L/wet72.zip"
