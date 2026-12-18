# Archived rock-coast fauna sprite review
Nine verified historical `echo_shard` CustomModelData paths are retained in
the identity record. The `After` pictures are authored separately at 16px and
32px using literal pixel geometry. The `Before` uses actual retained legacy
export pixels at matching nearest-sampled sizes; compare on both backgrounds.

| CMD | Review label | Readability target |
| --- | --- | --- |
| 430261 | Brine Shell | One low, ribbed bivalve with a curved edge |
| 430262 | Abyss Valve | Broader, asymmetric spines and a dark recessed seat |
| 430381 | Shell Guard | One rounded fan, converging ribs and warm nacre |
| 430382 | Twin Scallop | Clearly divided pair of little ochre shells |
| 430383 | Imperial Nacre | Pointed crown edge and pearlescent sectional lines |
| 430301 | Onix Tail | Broken S-curve built from diminishing rock segments |
| 430521 | Iron Scute | Curved wedge of slate-grey armoured hide |
| 430821 | Stone Shingle | Thin weathered sliver with a chipped upper seam |
| 430822 | Sediment Stack | Compact ochre terraces, not another shingle |

Generate with `python archived_rock_coast_drop_redraw.py MODELS.zip Legacy-Catalog.json OUT`
and Pillow 11.3.0. The pinned old ZIP and catalog are validated before export.
Set `ORIGINS_ARCHIVED_MODELS` and `ORIGINS_ARCHIVED_CATALOG` for exact-input tests.
The review ZIP is not a mountable pack: it changes no Item dispatch, runtime
issuance, drop rate, species progression, recipes, or default artwork.
