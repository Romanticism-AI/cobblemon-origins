# Windfeather Bow V3 · canonical F004 / Pidgey (OFF art candidate)

Canonical registry identity `origins_signature:f004/windfeather_bow` is retained. The current selected flat32 icon (exact original RGBA pin) remains untouched. The previous held source is a separate 23-cuboid geometry study, not an automatically installed item.

The new design is a compact, aerodynamic, warm recurve in contrast to the longer violet F013 archival bow. Cream layered feather laminations, swept tapered outer flight vanes, blue-green horn reinforcement, brass cuffs, saddle-leather grip, bone nocks and linen string are original geometry and face-specific hand-keyed pixel panels. Upper limb carries an extra split flight vane, creating a different silhouette without oversized arbitrary ornaments. A second full-draw art state actually changes both limb centerlines, flexing nocks inward and downward to meet two taut rotated string segments at one exact nocking point; **this is geometry only, not a gameplay animation/predicate**.

- 67 idle / 69 draw editable Blockbench cuboids are independently exported as Java item models, with exact face textures and 402 / 414 native UV faces; all respective geometry is connected. Exact official Minecraft 1.21.1 client parser verifies all coordinates, rotations and UV faces. Actual stock ItemTransform/PoseStack matrices from the client are used in offline studio model comparisons, including GUI, first-person and third-person. No client window or authenticated player was used.
- Stock GUI/fixed bounds are centered and fit, and both held-grip anchor targets align. The authored central braced channel remains clear and both cord endpoints lie in the actual model nocks. Same-facing Z coplanar overlap check is zero in both states.
- Two independent 16×16 and 32×32 hand-keyed inventory alternatives are inspected on light/dark slots. Existing selected icon remains unchanged.
- Review ZIP contains only new candidate BB/Java/texture files, alternative icons and proof. No selector, pack metadata, mounted resource, action hook or grant.

## Reproduction

```
python build.py /tmp/windfeather-v3
```

Use the shared actual official `NightwatchPoseAudit.java` in `../nightwatch-longbow-identity-v3/` to produce `idle-Native-Pose.json` and `draw-Native-Pose.json` from exact client/library JARs (new grip XYZ `5.15 8 8`, prior held grip `10.4 8 8`). Run the shared official `qa/VanillaItemModelAudit.java` for negative rotation and extent controls. Use its `render_pose.py` with Blender to render exact Java model/atlas/actual stock matrix proof into `idle-renders`, `draw-renders` and `prior-renders`.

```
python verify.py /tmp/windfeather-v3 /path/to/prior/held/model.json /path/to/selected/prior32.png
python make_board.py /tmp/windfeather-v3 /path/to/selected/prior32.png
```

This is a pending independent visual review, not evidence of equipped player appearance or runtime bow mechanics.
