# Iceglass Moraine Sill (OFF)

This is one dry spur from the retained Iceglass route across the largest
detached Articuno substrate segment. Its centre lies well off the Relay
entrance and is not a Whiteout access gate. Five parallel 15-edge lanes
cross the gap at ordinary one-block-or-less grades. The five centre-line
rows are an explicit cut, not a width selected from an approximate map.
Only 70 previously empty columns (980 andesite/tuff/snow blocks) were
added. All old occupied voxels, plus 54 other region byte streams, remain
unchanged.

The Articuno substrate survey found 875,941 top columns, split into
1,254 components by the existing dry-height model. The chosen landing
connects the largest one, 656,837 columns. The separate 211,177-column
component remains detached; an earlier short sill to that component was
rejected and is not included. The number of connected top columns is not
a playable-map area, wildlife test or completed realm census.

The archive changes just `region/r.-4.-4.mca` from the exact
55-region detached comparison. It does not bundle the optional Zapdos
tie. The historical Twelve Fields archive is a different lineage.
No deployment was requested or performed.

## Reproduce

From the repository root, substitute the exact matched substrate,
complete codec comparison and late-review archives identified by the
receipt:

```sh
python3 -B world-zero/continental/iceglass_moraine_sill.py \
  --source MATCHED_ARTICUNO_MOLTRES.zip --codec THREE_REALM_CODEC.zip \
  --late LATE_REVIEW.zip --out NEW_SILL_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_SILL_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_iceglass_moraine_sill.py \
  --geometry NEW_SILL_REVIEW.zip --prior EXACT_LATE_REVIEW_ROUTES.json \
  --source MATCHED_ARTICUNO_MOLTRES.zip --codec THREE_REALM_CODEC.zip \
  --late LATE_REVIEW.zip
python3 -B world-zero/continental/test_iceglass_moraine_sill.py \
  --source MATCHED_ARTICUNO_MOLTRES.zip --codec THREE_REALM_CODEC.zip \
  --late LATE_REVIEW.zip
```

**Visual hold.** Exact stock-textured eye raycasts show the new passage
from both shores where it was previously empty. The straight crossing
still reads like a narrow causeway against a uniform cut in the
underlying detached bank; it is not approved as finished terrain. The
raycast is not from a graphical Minecraft session. The native evidence
is Mojang's offline Anvil reader and a dry support/headroom graph. It
does not certify a client walk, realm progression rules, mobs, weather,
or any live server.
