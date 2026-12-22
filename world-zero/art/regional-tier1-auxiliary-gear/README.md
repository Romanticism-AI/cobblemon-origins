# Tier I auxiliary regional equipment concepts (OFF)

Fifteen additional native16 original concept arts for the exact 126-row
basic draft index (9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0).
This expands the first 15-item regional art kit to 30 distinct Tier I items;
the 12 remaining role weapons are separate.

| Realm | Legs | Necklace | Defense ring | Relic | Warrior shield |
|---|---|---|---|---|---|
| Articuno | Frostpine Wool Trousers | Frostpine Pinebone Pendant | Frostpine Hearth Ring | Frostpine Winter Charm | Frostpine Timber Buckler |
| Zapdos | Reedlock Reed Legwraps | Reedlock River Cord | Reedlock Storm Ring | Reedlock Stormreed Talisman | Reedlock Reed Buckler |
| Moltres | Ashford Tuff Legguards | Ashford Cinder Pendant | Ashford Ashguard Band | Ashford Coalheart Charm | Ashford Forge Buckler |

All exact draft labels, canonical region identities, Tier I/level 1,
slot, role mask, defense-ring group and proposed native carrier
cross-check the inactive basic native index. The manual source uses
same visual palette families as the first art kit but differs in
physical material assembly: padded wool, wrapped reedweb and angular
tuff plates; tooth pendant, river cord and cinder-stone drop; warm
wooden ring, upright gold/green ring and rounded dark ashguard;
runewood ice charm, short reed fan talisman and copper-encased coal;
round wood buckler, tall horizontal weave reed buckler and squat
angular metal plate buckler. No item IDs beyond parent-proposed
semantic identity, model codes, recipes, issuance, equipped model
or effects are changed.

The defense ring silhouettes independently compare to the first
art kit's exact literal offense ring source. Maximum shifted
opaque-mask overlap ~0.78 Frostpine, 0.56 Reedlock, 0.72 Ashford:
similar material family but distinct bands, with real transparent
inner apertures. Same-slot region masks are distinct; only a
structural diagnostic. Shield skin from the official stock client
is a 64px model texture reference rather than a flat inventory PNG;
armor/material 16px references and all stock SHA witnesses stay
outside the original-only archive. User board has actual native
16px dark/light and shape-only cards. Early-tier forms are simple
rather than ornate; not a native equipped-armor/client acceptance.

```sh
python world-zero/art/regional-tier1-auxiliary-gear/build_review.py \
 EXACT_JAVA_1_21_1_CLIENT.jar EXACT_BASIC_NATIVE_INDEX.json NEW_REVIEW.zip NEW_BOARD.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 ORIGINS_BASIC_INDEX=EXACT_BASIC_NATIVE_INDEX.json \
 python world-zero/art/regional-tier1-auxiliary-gear/test_review.py -v
```

Requires the first regional gear concept source in the adjacent
directory, exact manual SHA 66bd1d35dd8699b6c61e78f06909cda236954c8635b8f4cb7546505962437860.
Three focused tests: 15 connected transparent-margin literal images,
ring holes, clipping refusal, exact basic index/role/slot/affix marker,
same-slot and cross-ring comparison, deterministic original-only
review archive. No runtime registration, custom model data or server.
