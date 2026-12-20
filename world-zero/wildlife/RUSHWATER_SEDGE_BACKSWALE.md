# Rushwater Sedge Backswale (OFF)

A wooded, raised bank wraps an irregular dry clay swale south of the
original Rushwater–Reedglass trail. Low scrub gives cover below the
trail while the sunken seasonal channel defines the habitat; it does
not need a sign, a square platform or another bird. The new 3,974 dry
columns occupy empty Zapdos reserve space. Existing occupied columns,
the travel corridor and 54 other Anvil regions remain unchanged.

**F005 Psyduck** is user-approved for Zapdos in the exact Stage II
catalogue. Level 3 at this site is a local design proposal. Exposed clay
beside a seasonal channel provides the physical fit, not a spawn
condition, boss permission, or evidence of active aquatic behavior.
The nine adjacent clay feet have 27 clear body-space cells. From a
separate supported stance, the exact eye ray points into the bed;
14 reciprocal dry edges withdraw behind cover and break that ray.
There is no fluid, provider, static node, encounter, progression,
drop, resource payment or travel unlock.

| Measured native dry graph | Edges |
|---|---:|
| Spearow stance → Reedglass Sluice, before and after | 1,542 |
| Spearow stance → observation | 842 |
| Observation → Reedglass Sluice | 774 |
| Additional optional traversal via observation | 74 |
| Observation → covered withdrawal | 14 |
| Observation → retained road tie | 48 |

All 171 pairs between the 19 old portal footings keep their original
distances. The new bank therefore contributes no shortcut to the
inherited dry network. This is an offline support/headroom graph,
not a player traversal time or an alpha completion metric.

## Reproduce

```sh
python3 -B world-zero/wildlife/rushwater_sedge_backswale.py \
  --parent EXACT_FOUR_ACCESSES.zip --mask-path Continental-Masks.json.gz \
  --catalog EXACT_STAGE_II_CATALOG.json --out NEW_BACKSWALE_REVIEW.zip > NEW_PROOF.json
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_BACKSWALE_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_rushwater_sedge_backswale.py \
  --terrain NEW_BACKSWALE_REVIEW.zip --parent EXACT_FOUR_ACCESSES.zip --proof NEW_PROOF.json
python3 -B world-zero/wildlife/test_rushwater_sedge_backswale.py \
  --parent EXACT_FOUR_ACCESSES.zip --mask Continental-Masks.json.gz \
  --catalog EXACT_STAGE_II_CATALOG.json
```

**Visual hold.** Same-position stock-textured raycasts show a wooded
raised bank from the main route and a continuous curved dry clay bed
inside. The turn into it still needs a stronger naturally readable
cue, and unfinished land remains beyond the outer lip. This is not a
graphical Minecraft session or an approval to add entities or deploy
the geometry.
