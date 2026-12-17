# Private reviewed terrain triple

Second opt-in world, not a replacement for the default world or the reviewed
Iceglass + Ashen Crown pair. This composes that exact pair with precisely the
independently tested Galespine lee spall region in Zapdos. It does not apply any
other optional terrain, add spawns, trigger puzzles, grant items, or enable gates.

The exact Galespine source archive supplies a literal Anvil region, not a fresh
terrain export. Only its original chunk (145, -40) changes relative to the pair.
The independent decoder requires all 42 authored air-to-solid coordinates and
materials, all pre-existing cells, the other 203 chunk payloads, and no extra
chunks. The scoped decoder recognizes vanilla moss only for this exact edit. The
whole result then passes the official Mojang 1.21.1 reader and the standard
runtime compiler/parser. The assembled rehearsal may differ from the pair
only in one region and three updated build receipts. All 18 runtime packs,
level metadata, server properties and whitelist policy stay byte-identical.
The three standalone native route/sight receipts are preserved as separate files,
not represented as a simultaneous gameplay run.

Run on the same source bundle used for the pair (see
`PRIVATE_REVIEWED_TERRAIN_PAIR.md`). For Galespine source and native contour,
see `../continental/GALESPINE-LEE-SPALL.md`. Choose a new output directory.

```sh
python world-zero/qa/build_reviewed_terrain_triple.py \
  --hosted HOSTED_REHEARSAL_ZIP --pair-geometry EXACT_PAIR_GEOMETRY_ZIP \
  --pair-meta EXACT_PAIR_REGION_PREVIEW_VERIFICATION_JSON \
  --pair-rehearsal EXACT_PAIR_REHEARSAL_ZIP \
  --galespine-geometry REVIEWED_GALESPINE_REGION_ZIP \
  --galespine-native GALESPINE_NATIVE_CONTOUR_JSON \
  --iceglass-native ICEGLASS_NATIVE_CONTOUR_JSON \
  --ashen-native ASHEN_CROWN_NATIVE_CONTOUR_JSON \
  --evidence-root CANONICAL_SOURCE_ROOT --dungeons EXACT_REVIEWED_DUNGEON_BUNDLE \
  --catalog STAGE_II_JSON --core REFERENCE_CORE_ZIP \
  --server-jar OFFICIAL_MOJANG_JAR --output NEW_REVIEW_DIRECTORY
```

Output includes `Private-Reviewed-Terrain-Triple-Proof.json`, both new ZIPs
and the three unchanged native contour receipts. This offline compiler does not
boot a gameplay server, accept an EULA, alter the paired artifact, admit the
triple to a gameplay runner, or verify graphical quality/authenticated Cobblemon.

## Separately authorized native follow-up

```sh
bash world-zero/qa/gameplay/test_reviewed_terrain_triple.sh \
  EXACT_TRIPLE_REHEARSAL_ZIP REPORT_JSON MOJANG_SERVER_JAR --accept-eula-for-this-fixture
```

The distinct private mode requires the pinned source archive, geometry and
region manifest and all three literal region digests before EULA creation or
Java startup. It runs only in a fresh disposable Vanilla Java 1.21.1 copy with
loopback bots, using the existing level-one home/class adoption and disarming
it at exit. Three ordinary bot sessions are sequential in the same process and
world: Ashen Crown entrance and rim return, Iceglass descent and optics, then
Galespine contour and six first-hit sightlines. The inherited scenarios place
bots at the established approach points before checking movement; they do not
walk between kingdoms. No dungeon authority, hunting, battle, reward or
authenticated graphical client is required or claimed. The preflight test
uses a deliberately inert Java sentinel and never boots a world.
