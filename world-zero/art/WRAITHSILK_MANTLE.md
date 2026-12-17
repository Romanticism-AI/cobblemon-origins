# Wraithsilk Mantle — F012 signature garment visual candidate

The archived F012 Stage II v0.18 Frillish revision names **Wraithsilk Mantle**
and explicitly retains the prior membrane-and-tentacle direction. In the
pinned registry db6e4a1 (SHA-256 `4c547803…`) F012 is a user-approved
Articuno **Guardian — Abyssal Warden** design direction. Numbing Veil, current
poison values, rarity, recipes, and mechanics are not activated or certified
by this asset.

An open padded collar holds two pearl pins. Irregular draped membrane lobes
and thin tendril ends have separate swatches and an inner blue lining. These
are original silhouette/color choices, not additional canon. The shoulder
volume and garment opening are modelled, not fit-tested. This exported Java
Block/Item inventory model does **not** implement an equipped armor layer,
transparency or cloth motion, and there is no native hand or head mapping.
Only GUI, fixed and ground display poses are included. No item ID, shared
stock carrier, resource-pack mount or runtime override is provided.

Build: `python world-zero/art/wraithsilk_mantle.py --out /new/art-directory`.
Test: `python world-zero/art/test_wraithsilk_mantle.py`.
External render: `blender -b --python world-zero/art/render_wraithsilk_mantle.py -- /art-directory /new/review-directory`.
The render consumes its exact Java geometry and atlas; it is not Minecraft.
