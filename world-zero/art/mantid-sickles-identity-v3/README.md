# Mantid Sickles V3 · canonical F054 Scyther art review (OFF)

The canonical registry identity `origins_signature:f054/mantid_sickles` remains unchanged; the selected current flat inventory art is preserved byte-identically. This is a new art candidate for the old tiny hook/blade silhouette, not a weapon mechanic.

Original articulated chitin sickle geometry has a green segmented carapace spine and thick sockets, tapered pale concave blade/bevel, fine curved tip, bronze collar and dark wrapped hand grip. Individual left and right art models are exact physical mirrors with distinct Blockbench UUIDs, and share original hand-keyed pixel atlas/face UVs. The pair is a separate inventory-only composition of two nonintersecting components with no first-/third-person pair poses or invented dual-hand selector. Inventory alternatives have exactly two independently separated, mirrored sickle silhouettes; the 32px version shows the blade curve more clearly.

Actual official Minecraft 1.21.1 model parser accepts 51 cuboids/306 faces for each single weapon, and 102/612 for the pair. The official stock ItemTransform/PoseStack methods provide actual display matrices; the individual hand grips align to explicit stock-style anchor points, native GUI/fixed frames center the silhouettes without clipping, and all new full studio renders are uncropped. The rendered studio comparison uses exactly parsed Java geometry and atlas in offline Blender, not a native equipped player or a gameplay test. No overlapping same-facing Z face planes occur. All artwork remains OFF and pending independent visual review.

## Rebuild

```
python build.py /tmp/mantid-v3
```

Use the shared `../nightwatch-longbow-identity-v3/NightwatchPoseAudit.java` with the exact released official client and bundled libraries for actual transforms into `left-Native-Pose.json`, `right-Native-Pose.json`, `pair-Native-Pose.json` (new authored grip XYZ 8, 4.8, 8), plus shared `qa/VanillaItemModelAudit.java` invalid rotation and extent cases. Render each exact model/atlas/pose using `render_pose.py` in Blender; prior native right/pair source renders are separate. Then run:

```
python verify.py /tmp/mantid-v3 /path/to/selected/prior.png /path/to/prior/pair/model.json
python make_board.py /tmp/mantid-v3 /path/to/selected/prior.png
```

The generated review ZIP contains no pack metadata, item selectors, runtime equipment assignment or grant authority.
