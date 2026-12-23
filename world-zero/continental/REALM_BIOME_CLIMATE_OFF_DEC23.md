# Realm biome and curated climate review (OFF)

**Do not repin or mount these worlds.** The existing exact e549 world uses
singleton plains section palettes (even glacier and volcanic land). Geometry
and local ecological composition alone do not change the native biome. The
following are independently replayable, separate biome-only test archives:

- Uniform prototype b6367b9f13d78794a75a51db434ed217fc5e047668ee7b603481a49c42dc2f70:
  snowy_taiga in one Frostpine chunk, swamp in one Reedlock chunk, badlands
  in one Outwash chunk. Six pre-existing sections, 384 native quart cells.
  8,755 non-air block states, including 109 source-water cells, unchanged;
  all non-biome NBT reversible byte-exact, including heights/entities.
- Mixed successor e9dc1b833014f04afd0136e1894a466bbaaba78cd716ac1f5bff2835e93d50ed:
  in the same Reedlock packet, 6 of 16 horizontal quart columns intersect the
  actual source footprint, and the remaining 10 are dry. Two sections:
  48 swamp, 80 plains quart cells. No native block changes. Existing Articuno
  and Moltres packet palettes from the uniform prototype remain exact.
- The actual Mojang 1.21.1 ChunkSerializer native registry/biome codec
  decoded all 64 vanilla biome holders, exact palette roundtrips, all
  24,576 compared native block positions exact. No level boot for this audit.

## Actual stock visual distinctions

| Biome | Foliage RGB | Base grass RGB | Water RGB | Temperature / precipitation |
|---|---|---|---|---|
| Plains | 119,171,47 | 145,189,89 | 63,118,228 | 0.8 / yes |
| Snowy taiga | 96,161,123 | 128,180,151 | 61,87,214 | -0.5 / yes |
| Swamp | 106,112,57 | 106,196,78 | 97,123,100 | 0.8 / yes |
| Badlands | 158,129,77 | 144,129,77 | 63,118,228 | 2.0 / no |

These are from the exact official 1.21.1 biome definitions and color maps.
Swamp's grass modifier is positional, so its base map value is not a final
client-pixel prediction. Spruce and birch fixed foliage colors do not follow
the general biome tint. The all-plains stock central preview now optionally
uses the actual plains foliage color only after checking every loaded clip
section is plains. It is still not a native client screenshot.

## Native source-water risk and proposed policy

The exact official ServerChunkCache native randomTickSpeed value is passed to
ServerLevel.tickChunk. The iceandsnow loop samples at random bound 48 per
positive rule step. Its native precipitation helper calls Biome.shouldFreeze
and writes the actual ICE block **before** the rain check. Therefore merely
turning off weather cycling or setting clear skies does not protect cold
source-water. Snowy taiga can freeze exposed authored fishing pools.

Independent native Fabric/Cobblemon GameTest, with the exact translated
Rimewood source-water fixture (108 level-0 sources in 54 columns, 540 real
source/stone/air states), mounted native snowy_taiga holders. While in clear
weather, the actual stock precipitation helper demonstrably froze a source.
After restoring it, the test set actual randomTickSpeed to 0, ran 512 real
native tickChunk calls under the zero rule and 50 subsequent native server
ticks, and retained all 108 source states. This is isolated fixture evidence,
not a native production world save or a client session.

**Candidate production policy, not installed:** dedicate the ORIGINS map to
curated resource cadence and curated fauna; before a biome install, require
explicit randomTickSpeed=0, controlled weather and stock natural-spawn
guards (vanilla doMobSpawning=false and Cobblemon natural spawn disabled).
Random tick suppression would also suppress ordinary vanilla random crop,
sapling, decay, ice and other state changes. Verify custom gathering and
Apricorn regrowth use explicit native scheduling and that no legacy ambient
random-growth authority remains. Scheduled block/fluid ticks and lightning
are separate risks: do not claim randomTickSpeed=0 protects every tile.
Require actual stopped-save/reopen verification, paid-resource conservation
and representative authenticated client visual/interaction tests before
promotion. No automatic realm-wide biome conversion, weather or spawn
activation follows these results.

For a future scalable biome map, classify exact signed horizontal terrain
and actual protected resource footprints into quart regions; preserve
neutral topology and blend transitions conservatively. Use exact native
codec validation on mixed palettes, all non-biome raw states unchanged, and
separate runtime guards before enabling real climate effects. Never apply
uniform cold palettes to protected water without this policy.

## Scalable native-input classification (still OFF)

derive_native_realm_biome_quart_plan.py directly decoded the current e549
native WORLD_SURFACE and exact top block palettes from all 52,822 packets /
107,358 existing sections. Native occupation is 13,159,641 columns and
827,514 nonempty 4×4 horizontal quarts, with all 2,283 source-water cells
counted. 29,384 mixed-realm or neutral quarts retain plains; no biome
classification extends across a signed ownership boundary. 1,722 protected
quarts and 847 cold-water-near quarts are marked separately for holds.
A 28-block neighborhood of actual top materials plus native altitude
classifies broad biome regions, rather than painting speculative empty
reserve surfaces.

The exact new stock identities snowy_plains (temperature 0.0, precipitation
true), windswept_hills (0.2, precipitation true), wooded_badlands and
eroded_badlands (both 2.0, precipitation false) are candidate labels only.
All three badlands variants have the same stock foliage/grass/water colors,
and badlands/eroded_badlands native JSON bytes are identical in the pinned
client. These labels cannot substitute for authored terrain/vegetation or
be sold as additional visual diversity. High windswept terrain may cool;
actual protected source tests are still required for any climate rollout.

The raster is a compact classification/evidence artifact, not an Anvil
write or playable biome install. No native XML test or client screenshot
claims are made for full-world biome conversion.

A separate native read-only CLEAR_ONLY settings predicate now exists:
NativeCuratedClimateRules. It never writes rules, subscribes hooks or
enables a runtime. In an isolated actual Fabric/Cobblemon GameTest it
required the real server-thread exact overworld, the existing curated
stock guard, randomTickSpeed=0, automatic weather and fire disabled, and
actual clear/no thunder. Eight deliberate real rule/weather flips were
refused, both missing-context calls and the off-server-thread attempt
were refused, and the restored exact fixture settings passed. The
production coordinator still does not mount this gate.
