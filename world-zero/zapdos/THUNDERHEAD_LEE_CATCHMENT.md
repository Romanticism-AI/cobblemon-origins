# Thunderhead Lee Catchment (offline visual hold)

A continuous Zapdos landform on the west side of the existing road from
Fulgar Runworks to Thunderhead Array. The wind-facing tuff/andesite spine
shelters a lower clay seep, moss shelves, and clustered spruce. Two wide,
tapered tributary aprons meet the existing road on old ground. Two
low stone wings flank a broad breach in the wash; their former role was
to divert silt, not bar a player path. There are no new map markers,
gathering nodes, fluid blocks, species, boss gates, or gameplay packs.

The exact extended broad review gains 88,385 reserve-owned contiguous
columns in one region. A surface/headroom check from both road ties
covers 87,903 columns, including the clay reach and upper spur. Both old
road ties and all old voxels are kept; 41 other regions and 109
unaffected old chunk packets in the edited region are byte-identical.
The private review thus has 359,698 authored Zapdos columns
(Articuno 292,466; Moltres 331,396; neutral 17,946). This is a top-column
census, not a completed realm or a walkable area percentage.

The old dry road between the two checked contacts was 212 steps; the
new shortest is 196, while a route entirely across the added land takes
204. The clay reach is 235 or 161 steps from those contacts. The exact
21-waypoint independent continental audit is included in the JSON
receipt; no runtime or client movement was tested.

## Reproduce

Use the exact `--material-v2` Scoria review (SHA starts `46eb862f`),
the source-generated continental reserve mask, and the standard pinned
Mojang Java 1.21.1 bundle. From the repository root:

```sh
python3 -B world-zero/zapdos/thunderhead_lee_catchment.py \
  --geometry SCORIA_MATERIAL_V2_COMPARISON.zip --mask-path Continental-Masks.json.gz \
  --out NEW_THUNDERHEAD_REVIEW.zip --proof NEW_THUNDERHEAD_PROOF.json
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_THUNDERHEAD_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/zapdos/test_thunderhead_lee_catchment.py \
  --geometry SCORIA_MATERIAL_V2_COMPARISON.zip --mask Continental-Masks.json.gz \
  --routes world-zero/qa/evidence/Extended-Scoria-Material-V2-Routes.json \
  --receipt world-zero/qa/evidence/Thunderhead-Lee-Catchment-Offline.json
```

The exact compiler can only update the comparison it pins: it is not
the 835,406-column sealed Twelve Fields rehearsal. Historical Rainwake
also edits r.4.-1; neither replacement nor compatibility is established,
and any combined candidate requires exact three-way reconciliation.

**Visual hold:** Matched offline eye rays using the exact stock 1.21.1
textures show both apron silhouettes and a planted upper lee. The old
views had 2.55% and 0% ground-visible rays, now 78.97% and 80.79%.
Ground coverage is not art approval. The interior clay wall still
reads too uniformly from low footing, and the deflector is not legible
from the normal approaches. The raycast is not a Minecraft screenshot,
omits non-solid grass, and does not represent client shaders. No
installation, authenticated visit, spawning, fluid behavior, resource
harvesting or gameplay is certified.
