# Cistern Fitting | isolated art candidate, Java 1.21.1
This Emberwell Artisan repair part had no dedicated art in the reviewed
art/regional sources. It is not a second ingot: a stepped copper jaw carries
a visible verdigris seat and square basalt closure with a warm central pin.
The open sideways mouth reads in the manually drawn 32 px silhouette and
actually continues through the geometry. The pale rim is intentionally
warm beside the small green inlay, unlike a glowing enchanted material.

The editable Blockbench file embeds its pixel atlas. The namespaced Java models
provide separate held geometry and flat inventory sprite. The candidate is
not a resource pack: it has no `pack.mcmeta`, vanilla overrides, data pack,
recipe, or issuer. All three established Q1–Q3 workshop outputs remain
`minecraft:copper_ingot` with CMD `423244` and the same `origins_craft`
quality payload. The sprite deliberately does not suggest a visual grade
distinction that the single CMD would not support. The packaged identity
record is for review, not a Minecraft dispatch file.

From the repository root:

```sh
python world-zero/art/cistern_fitting.py --source world-zero --out Cistern-Fitting-Art.zip
python -m unittest discover -s world-zero/art -p test_cistern_fitting.py
blender --background --factory-startup --python world-zero/art/render_cistern_fitting.py -- Cistern-Fitting-Art.zip NEW_STUDIO_FOLDER
```

Studio angles render the exact Java geometry/texture but do not constitute
actual Minecraft UI, display-transform testing, or Blockbench editor QA.
