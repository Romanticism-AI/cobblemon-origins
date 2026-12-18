# Walked original Slatewake on the three-realm terrain edition

This builder extends only the exact previously composed original geometry.
The new Slatewake region is byte-pinned and preserves the initial Rimefold.
It adds 49,409 columns and 304,037 dry blocks. The 41 other region members
stay byte-identical to the parent edition, including Splitreed and Kilnward.
39 region members remain identical to the six-region base as well.

The final geometry-only export includes 4,599 Mojang-decodable chunks,
8,956 sections, 732,741 top columns and 5,097,901 dry blocks. The exact
Slatewake region was separately walked as an ordinary Articuno profile.
This output does not provide a server save, EULA, datapacks, authority to
launch, optional Driftglass lee shelter, integrated native gameplay proof,
or approved Cobblemon features. Independent receipts are never combined to
claim the whole server or the graphical experience passed.

```sh
python -B world-zero/qa/gameplay/compose_private_slatewake_extension.py \
  --triple EXACT_THREE_GEOMETRY_ZIP --slatewake EXACT_ORIGINAL_SLATEWAKE_ZIP \
  --java ABSOLUTE_JAVA21 --server-jar PINNED_MOJANG_1_21_1 \
  --out NEW_TERRAIN_ONLY_ZIP --receipt NEW_PROOF_JSON
```
