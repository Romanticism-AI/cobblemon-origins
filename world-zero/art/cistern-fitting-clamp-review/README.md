# Cistern Fitting | manual clamp study
Review-only source, not a resource pack. The 32×32 sprite uses 16 opaque
colors and 461 four-connected texels, with a transparent outer border.
The previous fitting silhouette is closer to an open ring. This candidate
has unequal jaws, two gripping faces, a visible screw and a T-handle.
At 32px those forms read more clearly; at 16px on a dark background the
fine screw is less legible and it can still resemble a G. The stock lock-and-pin 3D geometry is not an exact match. A new separate
23-part clamp model matches the new icon instead, with an open 1.32-unit
pressure gap and connected editable geometry. Studio front and oblique
views show a recognizable clamp; its masonry-like frame could still use
material refinement. Do not mount the icon or model alone. Actual client
held/inventory review is unverified; no stock pack IDs, textures or models
changed.

```sh
python world-zero/art/cistern-fitting-clamp-review/export.py new-review-directory
python world-zero/art/cistern-fitting-clamp-review/model.py new-model-directory
blender --background --python world-zero/art/cistern-fitting-clamp-review/render.py -- new-model-directory new-studio-render-directory
```

The export contains original pixels and a light/dark simulated size
comparison, not Minecraft screenshots. The palette and rows are keyed
manually, not copied from any reference pack. Source old icon: exact
`cistern_fitting.py` from the base revision recorded in pixels.json.
