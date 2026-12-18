# Private three-expansion terrain audit, no launch

Compose original Rimefold Basin (no talus), Splitreed Backwater and original Kilnward Fumarole Basin against the same immutable reviewed-six Anvil and rehearsal pair. Neither the combined double-terrain result nor any optional asset overlay is used as the new base. Each exact source, proof and new region digest is checked independently before any output.

- Three replacements only: `r.-4.-2.mca`, `r.1.1.mca`, `r.-3.4.mca`. All 39 other Anvil region archive members and all pre-existing occupied columns are unchanged. The additions account for 29,337 columns and 148,605 blocks.
- Mojang's offline 1.21.1 RegionFile/NBT/block-state codec independently read 4,373 chunks, 8,545 sections and 4,793,864 blocks. This audit does not start a Minecraft server.
- The separate staged byte comparison proves the original `level.dat` and the 17 compatible canonical Vanilla datapacks are byte-identical. The native Field Signs pack is intentionally excluded as in the baseline Vanilla prep. The temporary pinned server jar is removed from the stage. No EULA file, logs, session lock, player save, new authority or launch entry. This staged folder is only for review.
- No combined three-region walk has been run. Prior source proofs identify only the separate terrain walks and the earlier two-region fixture. That is not evidence for a three-region live game or for authenticated Cobblemon. Do not substitute the offline artifact in any existing single/two-terrain runner.

```sh
python world-zero/qa/gameplay/compose_private_three_expansions.py \
  --geometry "$SIX_GEOMETRY" --archive "$SIX_REHEARSAL" --rimefold "$ORIGINAL_RIMEFOLD" \
  --splitreed "$EXACT_SPLITREED" --kilnward "$EXACT_KILNWARD" --java "$JAVA_21" --server-jar "$MOJANG_1211" \
  --out-geometry "$OUT/Three-Geometry.zip" --out-overlay "$OUT/Three-Overlay.zip" \
  --out-receipt "$OUT/Three-Offline-Proof.json" --dry-stage "$OUT/Three-Stage-Dry"
ORIGINS_THREE_OFFLINE_EVIDENCE="$OUT" python world-zero/qa/gameplay/test_private_three_expansions.py
```

## Separate native runner contract

`stage_private_three_walks.py` requires all exact independent packages plus the proven dual region overlay and the exact three-region overlay. It writes the unchanged base-level and canonical packs with three guarded tread files; the generic runner, both single variants, and the dual variant all reject this package. A positive dry run validates all 42 region digests and 17 packs and exits before allocating a socket or running Java:

```sh
ORIGINS_THREE_EXPANSIONS_DRY=1 node world-zero/qa/gameplay/run.mjs "$EXACT_STAGED_FIXTURE" "$NONEXISTENT_REPORT" \
  --rimefold-splitreed-kilnward-geometry-only
```

The independently authorized native command is `test_private_three_walks.sh BASE ORIGINAL_RIMEFOLD SPLITREED DUAL KILNWARD TRIPLE NEW_REPORT PINNED_JAR --accept-eula-for-this-fixture`. It cannot pass without live movement of three independently placed ordinary profiles in the same save: Articuno Hunter (305+215), Zapdos Rogue (169+197), Moltres Mage (197+279), all with zero forced corrections, distinct original road contacts, unchanged authority and a clean save. The Moltres probe additionally requires three real first-hit/looking-away cues. Preparation and dry tests do not count as a native pass.

### Exact joint native walk

On this exact original-three edition, three normal profiles earned entry
and completed all their routes in a single disposable Minecraft Vanilla
1.21.1 save: Articuno Hunter 305 + 215, Zapdos Rogue 169 + 197, and Moltres
Mage 197 + 279, for 1,362 total edges. Each had one declared setup placement
and no subsequent forced movements. Both old road contacts and distinct
returns passed on every realm; the three real Kilnward first-hit/away
geometry cues also passed. The 17 original Vanilla packs were exact, room
and survey authority stayed OFF, entry gates disarmed after tests, and all
dimensions saved under a clean stop. Zero unexpected packet reads (the
three scoped recipe book omissions remain excluded).
Exact native receipt SHA-256:
`a2a5e0a4f3f39fe6fced06b32ae7a132d88383e96133aeaa150072dd1b47c3cd`.
No Slatewake, Gustbreak, talus, authenticated Cobblemon or graphical playtest
is included in this run.
