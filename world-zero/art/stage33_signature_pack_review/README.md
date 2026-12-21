# Stage33 independent signature display review

This is an optional, **unmounted**, art-only archive for the exact 1.21.1 client. Pure
v0.22 descriptor reservations are regenerated independently: all 106 named
pieces and 90 families, 102 model reservations and 102 immediate fallback
sentinels. The current Stage33 physical archive's exact 33 nested datapacks and
the independent 153-drop art candidate are checked for conflicts. No arbitrary
pack composition, native equipment slot, issuance or ownership is inferred.

97 selected preview routes (42 item-display models, 55 flat icons) span 89
families. The exact choices are locked in `choices.json`; five review holds
do not get selector entries, and four unresolved names have no model number
or selector. F011 remains source-only because its old slot profile preceded
later revisions. F007 Rift Ring's old amethyst carrier is intentionally not
aliased. Four held reference rasters are unattached texture files, not model
aliases. Inventory references for cuboid models are not their actual displayed
GUI icon. Neither worn armor nor draw/dual-handed state is implemented by
this neutral-carrier art-only selector.

Regenerate sources from original reviewed manually authored art and chosen
actual render reviews; choose the exact form only where source review justifies
it. Existing PNGs remain unchanged except the separate exact one-pixel border
corrections and the new F027 hand32 sight. No stock bitmaps are redistributed.
The pack's 1.21.1 stock fallback is only a model reference.

```sh
python collect.py "$CATALOG" "$SOURCES"
python build.py "$CATALOG" "$STAGE33" "$CLIENT" "$DROP_REVIEW" "$PACK"
python board.py "$PACK" "$HTML"
python verify_stock_codec.py "$PACK" "$CLIENT" "$OFFICIAL_SERVER" "$LIBS" "$PROOF"
```

The build requires the exact pinned stage33 and independent 153-drop pack
artifact. The latter is a collision witness only; it is not embedded into
this separate equipment pack. The official client model parser and ImageIO
are executed offline; no Minecraft clients or servers are started.
