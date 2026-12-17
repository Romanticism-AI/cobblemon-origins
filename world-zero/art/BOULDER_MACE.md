# Boulder Mace: F001 Stage II visual candidate

The v0.07 Stage II archived Geodude decisions identify **Boulder Mace** as a
one-handed signature item and name its interaction **Boulder Smash**. The
pinned Stage II registry (design source db6e4a1, SHA-256 `4c547803…`) marks
F001 user-approved as a design direction, not verified in implementation.
This candidate interprets the design through the shape of a dressed quarry
boulder with asymmetric impact faces, exposed pale strata, a suspended collar
and short wrapped grip. It does not change ability, stats, costs or effects.

Run `python world-zero/art/boulder_mace.py --out /new/art-directory`.
Editable Java Block/Item geometry, flat sprite and external vanilla model use
an original raster atlas. Tests verify six-face UV consistency between the
editable source and JSON, texture agreement, sprite readability at 32px, and
that no pack metadata or stock override is emitted. There is no live item ID
or mounting setup. Held poses have not been checked against Minecraft hands.

Run `blender -b --python world-zero/art/render_boulder_mace.py -- /art-directory /new/review-directory`.
Blender reads the exported Java model and atlas for external art review only.
The two rendered viewpoints are **not Minecraft or gameplay evidence**.
