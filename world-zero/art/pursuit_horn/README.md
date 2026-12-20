# Pursuit Horn — original editable review assets

An optional Houndour F075 Hunter relic concept, Artisan Q3 in Moltres,
with no active issuance or equipment. Original manual 32px icon: a smoked
ceramic curved call horn with blackened iron rims and brick-red lanyard.
Exact sprite RGBA SHA256 1506a6363c70ffc211d30ae4e7c20108b5c33ab02e40f7338983b43135dee82b.

Two distinct versions:
- Generic Blockbench **free** mesh (13 swept cross-sections, 208 quads
  for body and 60 for closed cord, two independently manifold components).
  Genuine through-lumen, not a painted black end. High-quality concept
  reference, not a Minecraft Java model.
- Editable Blockbench **java_block** and namespaced Minecraft Java JSON
  (41 connected cuboids with explicit legal rotations and UVs). Recessed
  bell has 36 checked empty points; bore closes deeper inside, unlike the
  generic model. UVs across all 246 faces match the 64px atlas and normalized
  Java texture units. Less smooth than the generic study.

The official pinned 1.21.1 **client model parser** decoded the exact
41-element JSON without opening a client or GPU; unsupported 30° rotation
and out-of-bounds coordinates were rejected by that parser. This is real
syntax/deserialization evidence only, not Blockbench GUI or native rendering
approval. Do not add selectors or publish the mesh as a vanilla item.

```sh
python3 -B world-zero/art/pursuit_horn/test_pursuit_horn.py
python3 -B world-zero/art/pursuit_horn/export_pursuit_horn.py \
  world-zero/art/pursuit_horn/pursuit_horn_source.json GENERIC_DIR
python3 -B world-zero/art/pursuit_horn/export_pursuit_horn_java.py \
  world-zero/art/pursuit_horn/pursuit_horn_java_source.json JAVA_DIR
python3 -B world-zero/qa/verify_signature_item_model.py \
  JAVA_DIR/assets/origins_pursuit_horn_review/models/item/pursuit_horn.json \
  EXACT_OFFICIAL_CLIENT.jar EXACT_OFFICIAL_SERVER.jar
```
Exact Java model SHA256 e92abe35100ab9387594bb19a34e2c9c0aa4e70e822c05b635eebc0a12e5876b.
Both original review models archive SHA256
64f806e956974d56c32280d3e7c48e645a43c4af90ed006dd1e95f9305d5110c.
