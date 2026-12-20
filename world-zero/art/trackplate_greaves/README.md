# Trackplate Greaves — editable item representation

Original optional Swinub F028, Artisan Q1, Articuno, Feet signature
design (agent-reviewed). Layered chilly steel shin plates over gray felt,
wide open cuffs and rear heel gaps; iron rivet details and low toe plates.
At 32px the silhouette reads armored gaiters, while at 16px dark it may
read ornate boots. Original 32px manual grid, not copied stock sprites.

Editable Java Blockbench model comprises two separate connected
26-cuboid gaiters. 54 open-cuff and 54 open-heel sampled points remain
empty. All 312 face UVs agree with the actual exported Java image atlas.
The exact Java client parser accepted 52 elements and rejected the two
malformed angle/extent negative controls. Review is not wearable Minecraft
armor geometry, and no native render, selector, item grant or equip effect
has been activated.

```sh
python3 -B world-zero/art/trackplate_greaves/test_trackplate_greaves.py
python3 -B world-zero/art/trackplate_greaves/export_trackplate_greaves.py \
  world-zero/art/trackplate_greaves/trackplate_greaves_source.json JAVA_DIR
python3 -B world-zero/qa/verify_signature_item_model.py \
  JAVA_DIR/assets/origins_trackplate_greaves_review/models/item/trackplate_greaves.json \
  EXACT_OFFICIAL_CLIENT.jar EXACT_OFFICIAL_SERVER.jar
```
Exact JSON SHA256 ce714a19fd657b8e32ae35a754b9b3acdec8c31acf83a3041c6715bfd09c87b1.
