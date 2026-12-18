# Broad three-realm fields · exact dry composition, private / OFF

The geometry-only recipe keeps the exact Twelve Fields pinned archive as the
sole source. It accepts exactly one separately reviewed dry additive input per
realm: final feathered Coldroot Drift Fan, dry-only Fulgar Backwater, and the
first exact reviewed Redmantle Fan. It rejects inferred digests, an input's
own proof substituted for the archive checksum, different same-region art,
the earlier Coldroot variant, Redmantle R2, wet Fulgar, and Driftbreak.

```sh
python3 -B world-zero/qa/compose_private_three_broad_fields.py \
  --terrain TWELVE.zip --mask EXACT_CONTINENT_MASK.json.gz \
  --articuno FINAL_COLDROOT.zip --zapdos DRY_FULGAR.zip \
  --moltres FIRST_RED_MANTLE.zip --out NEW_GEOMETRY.zip
```

Each input is held as hash-verified bytes and independently decoded from
native chunks. Exact dry canonical payload re-encoding protects block
properties and non-terrain metadata. There are no additions inside a
previously occupied column; every added column belongs to its exact realm
mask. Original timestamp tables and all untouched packet bytes are intact.
Only three region bytes are replaced; 39 other members remain byte-identical.
The archive holds only 42 native region members and its two geometry index
documents, with no level metadata, players, entities, resources, mods, packs,
or install instructions. The OFF result is not a save, route-play proof, or
native spawn, and is not in any default.

| Realm | Exact field | Added dry columns | Added dry voxels |
| --- | --- | ---: | ---: |
| Articuno | Coldroot Drift Fan | 16,856 | 483,760 |
| Zapdos | Fulgar Backwater | 14,588 | 102,169 |
| Moltres | Redmantle Fan | 10,064 | 182,571 |

Reviewed artifact SHA-256:
`2133b3bc46ba7038c3a30267c30eb8d48e1ee3af8ca611bd6a0b5a490c21a03e`.
The complete output has 876,914 occupied columns, 6,555,265 dry voxel
states, and 5,303 chunks. Re-run the official offline reader using
`verify_anvil_with_minecraft.py` and the pinned local Mojang 1.21.1 bundle.

Independent Mojang offline validation decoded all 5,303 chunks,
10,348 block-state sections and 6,555,265 dry blocks; a second composition
was byte-identical. The wrong wet input is refused before an output exists.
