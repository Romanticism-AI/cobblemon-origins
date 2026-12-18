# Private Rimefold + Splitreed dry geometry

This package composes the **original** individually native-walked Rimefold (not its later talus candidate) with the individually native-walked Splitreed Backwater. It starts from the exact reviewed six-region geometry. Only r.-4.-2.mca and r.1.1.mca change; every other Anvil region is byte-identical and all changes in the two replacement regions are additive in previously empty columns.

- 11,048 + 9,636 new columns; 46,869 + 57,851 blocks. The pinned Mojang 1.21.1 offline decoder reads 42 regions, 4,332 chunks, 8,473 sections, 4,749,979 blocks.
- No level.dat, packs, executable runtime or launch approval in the terrain artifact. SHA-256 geometry `9c7e8fc45698e74011ae3c800fddc5d4630124d9ea4b072adf3d590315515f19`; region-only patch `49276079ccf9e5623066e978f09ab575f5a8568ded28d85bfb0f9f56de970275`.
- The fixture starts from the immutable **original reviewed-six** rehearsal, keeps exactly its 17 compatible Vanilla canonical packs (the original Cobblemon Field Signs datapack is not loaded), and checks all 42 Anvil SHA-256 values, level metadata, pinned tread manifests, and explicit combined provenance. Neither stand-alone scope nor a generic scope can accept this combined fixture.
- The expected native scope is 520 edges of original Rimefold upper/lower route from its exact Moraine freight contacts under an ordinary Articuno Hunter, then 366 edges around both Splitreed banks under a separate ordinary Zapdos Rogue. One explicit setup at each old road start, no midpoint placements. Server-confirmed road contacts, verified foot cells, zero forced corrections, unchanged profile/authority, and clean save are required independently. This is not a same-player inter-realm journey nor a genuine authenticated Cobblemon/client proof.

```sh
python world-zero/qa/gameplay/compose_private_two_banks.py --geometry "$SIX_GEOMETRY" \
  --rimefold "$ORIGINAL_RIMEFOLD" --splitreed "$EXACT_SPLITREED" \
  --java "$JAVA_21" --server-jar "$MOJANG_1211" --out-geometry "$OUT/Combined-Geometry.zip" \
  --out-overlay "$OUT/Combined-Overlay.zip" --out-receipt "$OUT/Combined-Composition.json"
world-zero/qa/gameplay/test_private_two_banks.sh "$SIX_REHEARSAL" "$ORIGINAL_RIMEFOLD" \
  "$EXACT_SPLITREED" "$OUT/Combined-Overlay.zip" "$OUT/Native-Receipt.json" \
  "$MOJANG_1211" --accept-eula-for-this-fixture
```

The command is intentionally private, disposable and loopback-only. Do not use this as approval to boot a live save or publish a world.

### Exact native run

Both loops passed in the same private world with separate normally earned
Adventure profiles. Articuno walked 305 + 215 edges; Zapdos walked 169 + 197,
both using different return routes. There were no forced corrections after
the disclosed setup positions. The test retained old road contacts and the
ordinary scoped gate state, then disarmed the entry gates and saved all
dimensions with a clean stop. There were zero unexpected decoder reads;
two known oversized recipe book reads stayed explicitly excluded.
Verified native receipt SHA-256:
`b5713108a0f0e739054b59c78cfa4cb482cf7398621b5446033c71a15a6f7c9b`.
Neither Cobblemon gameplay nor actual in-client screenshots were involved.
