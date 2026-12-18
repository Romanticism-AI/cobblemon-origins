# Five private overlays: parser compatibility preflight

Run this before preparing any combined rehearsal. It consumes an immutable
reviewed rehearsal plus five independent OFF packs: Reedglass Gangboard,
Stormcut Handline, Fulgar Grounding, Whiteout Paired Crosswind, and Cinderline
Lost Return. It never creates a combined save, installs a pack, accepts the
EULA, boots Minecraft, or enables a feature.

```sh
python3 world-zero/qa/preflight_private_overlay_set.py \
  --hosted EXACT_HOSTED_865E_ZIP \
  --candidate EXACT_HOSTED_865E_ZIP_OR_REVIEWED_TRIPLE_ZIP \
  --overlay-dir DIRECTORY_WITH_THE_FIVE_OFF_ZIPS \
  --reference-core EXACT_STAGE20_REFERENCE_CORE_ZIP \
  --server-jar PINNED_MOJANG_1_21_1_JAR --java JAVA_21 \
  --report NEW_PRIVATE_REPORT.json
```

## Reviewed inputs and recovery

The script records exact SHA-256s and requires the canonical ZIP basenames.
The hosted archive and reference core were published by GitHub Actions run
[50081094311](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50081094311),
artifacts 17129308598 (`ORIGINS-Private-Rehearsal.zip`) and 17131629950
(`build/articuno/ORIGINS-World-Zero-1.21.1.zip`) respectively. Extract the
listed ZIP member, rather than passing the enclosing GitHub ZIP. The pinned
combined terrain triple is reconstructed by
[`build_reviewed_terrain_triple.py`](PRIVATE_REVIEWED_TERRAIN_TRIPLE.md),
using its independently reviewed inputs. A current CI archive with different
bytes is not a substitute.

The exact Fulgar, Whiteout, and Cinderline ZIPs were published by
[50094473185](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50094473185)
as artifacts 17136426648, 17137505096 and 17135039248. For Stormcut and
Reedglass use the existing source entry points, with the exact hosted archive,
matching sparse job, and matching proof:

- `world-zero/continental/thunderhead_handline.py` (Stormcut: `storm_12.json`,
  `Fulgar-Thunderhead-Approach-Proof.json`)
- `world-zero/continental/reedglass_gangboard.py` (Reedglass:
  `Reedglass-Sluice-L3-Sparse-Job.json`, `Reedglass-Sluice-L3-Proof.json`).
  If earlier local Reedglass output differs, rerun
  `world-zero/build_dungeon_terrain.py` with the matching continental mask,
  macro and landmark source folders before retrying. Do not relax the pins.

## What a pass means

Both candidate modes keep the same 18 canonical pack bytes and 42 region
members as the hosted baseline. The reviewed triple permits only the pinned
terrain and exact build receipts plus its previously reviewed documentation
change. It compares native chunk payloads in the three changed region files
and rejects a changed chunk inside the conservative overlay witness buffer
(two chunks around absolute command coordinates and selected embedded route
evidence). This is not a proof about arbitrary dynamic paths, execution or
gameplay state.

The actual pack set is inspected for resource overrides, unresolved static
references and objective-name collisions. The reference core supplies the
world preset to Mojang's parser but is not an installed pack. As in the
runtime compiler, only the Field Signs parser copy substitutes the three
Cobblemon selectors with Vanilla selectors; the actual pack remains
byte-identical on disk. A successful report is parser and static-compatibility
evidence only, not feature coexistence while armed, graphical quality,
native encounters, rewards, or an authenticated Cobblemon test.

## Disposable native load with admission sealed

Once the parser preflight passes, the same SHA-pinned inputs can be tried in
an isolated Vanilla Java server **without arming any optional overlay**:

```sh
python3 world-zero/qa/gameplay/check_five_overlay_boot.py \
  --hosted EXACT_HOSTED_865E_ZIP \
  --candidate EXACT_HOSTED_865E_ZIP_OR_REVIEWED_TRIPLE_ZIP \
  --overlay-dir DIRECTORY_WITH_THE_FIVE_OFF_ZIPS \
  --server-jar PINNED_MOJANG_1_21_1_JAR --java JAVA_21 \
  --report NEW_NATIVE_BOOT_REPORT.json --accept-eula-for-this-fixture
```

The runner uses a fresh disposable directory, loopback, online mode and an
empty enforced whitelist. It excludes the Cobblemon-only Field Signs pack
from Vanilla, checks that the five exact packs are enabled together while
their activation scores and both admission scores are all zero, saves cleanly,
then verifies the same conditions after a second process opens the save.
This proves a simultaneous **dormant** load and restart, not simultaneous
activation, puzzle play, native Cobblemon, or readiness for release.
