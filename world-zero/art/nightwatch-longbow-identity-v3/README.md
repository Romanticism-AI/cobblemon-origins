# Nightwatch Longbow · F013 Hoothoot archival HOLD (V3)

Original hand-authored alternative to the previous archival v2, **not a ratified item/title, gameplay recipe, carrier, or selector assignment**. The canonical distinct F013 Nightglass Visor remains untouched. The previously held bow is only an art reference.

- Longbow geometry enlarged from 24.21 to 32.53 model units, centered on a usable wrapped grip. Seven tapered segments per limb with recurved nocks and one continuous braced string. Original hand-keyed pixel atlas has narrow, material-specific face UVs instead of repeated square swatches. Outer crescent feather laminations, quiet leather layers and compact brass/amber owl-eye hardware add Hoothoot identity without blocking the central braced space.
- Every editable Blockbench cube has the same native Java dimensions, rotation, origin, texture and UV face. The actual official Minecraft 1.21.1 client parser checks 81 cubes, 486 original face UVs and rotation pivots/angles. Its own native ItemTransform/PoseStack application yields seven actual display matrices, including both first- and third-person hands. Left/right grip targets and GUI bounding projection are checked against the actual matrices. The previous v2 GUI projection clips its right boundary; v3 is centered with its whole silhouette contained.
- The actual Java cuboids/atlas and stock matrices are rendered **offline in Blender**, not as a native GPU screenshot or a real player's equipment. Full model views are unclipped; the small clasp detail is intentionally cropped. Separate hand-keyed 16×16 / 32×32 inventory icons are original source art and are not scaled duplicates.
- No production mount, animated draw mechanics, approval or inferred gameplay authority.

## Rebuild

1. `python build.py /tmp/nightwatch-v3` produces Java model, editable BBmodel, atlas, icon grids and geometry.
2. Compile/run the bundled `NightwatchPoseAudit.java` with the exact released Minecraft 1.21.1 client JAR and server-bundled library JARs. It takes model JSON, output proof JSON and authored grip XYZ (new: `4.75 8 8`; historical v2: `5.4 11 8`); run the shared `qa/VanillaItemModelAudit.java` for invalid angle/extent controls too.
3. `blender --background -t 2 --python render_pose.py -- model.json atlas.png Native-Pose.json new-renders` and likewise for the pinned v2 prior using its actual parser matrices.
4. `python verify.py /tmp/nightwatch-v3 ../nightwatch-longbow-identity-v2` checks geometry/texture/pose exactness and outputs a standalone noninstallable review ZIP. `python make_board.py /tmp/nightwatch-v3 ../nightwatch-longbow-identity-v2` compares both.

The package intentionally contains no `pack.mcmeta`, selector overrides, or approved item-issued metadata.
