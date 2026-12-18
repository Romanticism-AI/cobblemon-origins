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

The separate native walk helper is not enabled in default runs. It requires
the ordinary level-1 Zapdos Adventure player supported by the common hike
fixture, two signed contacts, 505 ridge edges outbound and 407 dry cleft
edges back. At Split Gauge it is designed to confirm actual calcite and copper
blocks, a first-hit ray and a look-away negative, alongside entity-grounded
command witnesses and unchanged control gates. Staging, the pinned Node
contract and offline geometry decoding do not themselves prove native play;
see the separate completed isolated result below.

## Exact native Gustbreak result (isolated)

The dedicated scope is now available as `--gustbreak-moor-only`. It admits
only the original Reviewed Six rehearsal plus the one exact Gustbreak region
and its signed tread marker; it cannot be combined with the Buckler or other
private terrain scopes. Repeat preflight with:

```sh
ORIGINS_GUSTBREAK_DRY=1 node world-zero/qa/gameplay/run.mjs \
  NEW_DRY_GUSTBREAK_DIRECTORY NOT_WRITTEN.json --gustbreak-moor-only
```

The preserved original immutable live receipt is
`Gustbreak-Native-Receipt.json`, SHA-256
`8759d11711953799a3c373af33230c096e9e076460354c7c5a8dc98a053e0ed9`.
An ordinary Zapdos Adventure player completed **912 native steps** (505
upper outward, 407 separate lower return) after one declared setup placement,
with zero forced corrections. All three signed Split Gauge targets (two
calcite, one copper block) returned positive first hits and negative
look-away controls. The character profile did not change; dungeon, survey
and resource gates stayed OFF throughout, the entry gates were disarmed
afterward, and the server stopped cleanly. The known protocol recipe-book
packet exclusion is preserved. This was not a live combined-world walk,
Minecraft graphical review, authenticated Cobblemon session or production
enablement. This rebase repeats the dry admission checks, not the live walk.

The offline dry tests also reject a mutated Gustbreak region, a generic mode
with its marker, and a Buckler/Gustbreak mixed run before starting Java.
Only the scoped wrapper accepts an explicit approval argument for launching
a future disposable repeat.

```sh
world-zero/qa/gameplay/test_gustbreak_native_walk.sh \
  EXACT_UNPLAYED_REVIEWED_SIX_DRY_DIRECTORY \
  review-input/ORIGINS-Private-Reviewed-Six-Rehearsal.zip \
  review-input/Gustbreak-Moor-Private.zip NEW-NATIVE-RECEIPT.json \
  --accept-eula-for-this-fixture
```
