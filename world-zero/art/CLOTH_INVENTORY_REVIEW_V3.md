# Cloth inventory review V3 (unmounted)

Concept studies via image generation helped reject the earlier shapes:
Harmony Ribbon should primarily read as folded satin, not a metal ring;
Thermal Mantle should show a broad roll collar and diagonal flowing cape
rather than an upright skirt. No generated pixels are imported. The authored
32×32 row grids are the actual editable source, including each transparent
pixel and palette cluster.

- Harmony Ribbon: 429 opaque pixels, bounding box (3,2)–(31,31) exclusive.
  Visible main loop with shaded interior, limited gold clasp and forked tail.
  At 16px dark it can still be read as a clothing accessory.
- Thermal Mantle: 534 opaque pixels, bounds (1,2)–(31,31) exclusive.
  Ivory top roll contrasted with deep teal diagonal cloth and broad folds.
  The root review recognized a cloak silhouette at the original 32px and
  distinguished it from the stock chestplate.

Stock slot (7,17,25,35) of vanilla Java 1.21.1 generic_54.png, pinned client
SHA1 30c73b1c5da787909b2f73340419fdf13b9def88. The stock lead and leather
chestplate provide small-scale reference, not imported custom art. The
review included 16px nearest-neighbor, enlarged 32px, light and dark
backdrops, and alpha-only silhouettes. Not a native Minecraft screenshot.

```sh
python3 -B world-zero/art/test_cloth_inventory_review_v3.py
python3 -B world-zero/art/cloth_inventory_review_v3.py Cloth-Review-DO-NOT-INSTALL.zip
```

Exact two-sprite archive SHA256
db50e3239f4b211210f42603d25fe831139c8b0c3c3f1af87a692183b0dbcd3e.
No resource-pack selector, held model, model data, issued equipment or
native build changed. No new art is considered approved for production.
