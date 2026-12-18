# Gustbreak · private five-field geometry and offline native preflight

These are separate workflows. The geometry composition takes only the
previous **42-region Slatewake + three fields geometry** (with Rimefold,
Splitreed and Kilnward), replaces one region payload with the exact pinned
Gustbreak candidate, and updates counts. It retains the other 41 region
entries and the existing README byte for byte, and checks there is no
world metadata, data pack or runtime in the output. It independently
decodes the result with the official Mojang 1.21.1 codecs, not a server.

```sh
python -B world-zero/qa/gameplay/compose_gustbreak_geometry.py \
  --geometry review-input/Slatewake-Four-Fields-Geometry.zip \
  --gustbreak review-input/Gustbreak-Moor-Private.zip \
  --server-jar "$PINNED_MOJANG_JAR" --java "$JAVA21" \
  --out NEW-Gustbreak-Five-Fields-Geometry.zip --receipt NEW-Gustbreak-Five-Fields-Proof.json
```

For a **future isolated native walk**, prepare directly against the existing
unplayed Reviewed Six dry fixture. It verifies the exact world member bytes,
including all 17 installed pack ZIPs; the existing omission of the optional
Field Signs ZIP is preserved, not introduced by this step. The stager only
changes the exact Gustbreak region in a copy and emits a tread plan; it never
accepts an EULA, starts a server, edits the existing fixture or touches the
assembled atlas geometry.

```sh
python -B world-zero/qa/gameplay/stage_gustbreak_native.py \
  --dry EXACT_UNPLAYED_REVIEWED_SIX_DRY_DIRECTORY \
  --rehearsal review-input/ORIGINS-Private-Reviewed-Six-Rehearsal.zip \
  --gustbreak review-input/Gustbreak-Moor-Private.zip --out NEW_DRY_GUSTBREAK_DIRECTORY
node world-zero/qa/gameplay/test_gustbreak_preflight.mjs NEW_DRY_GUSTBREAK_DIRECTORY
```

The separate native walk helper is not added to the default runner. It requires
the ordinary level-1 Zapdos Adventure player supported by the common hike
fixture, two signed contacts, 505 ridge edges outbound and 407 dry cleft
edges back. At Split Gauge it is designed to confirm actual calcite and copper
blocks, a first-hit ray and a look-away negative, alongside entity-grounded
command witnesses and unchanged control gates. Only the staging, pinned Node
contract/no-launch checks and offline geometry decoder were run; the live
walk, sightlines in a native client, and combined runtime are unverified.
