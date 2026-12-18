# Stonefist Gauntlets: F001 art only

Geodude is an approved Stage II Guardian direction. Its archived v0.07
equipment record (lines 83–88, zero-indexed in the extracted archive)
names Stonefist Gauntlets as the two-handed item and Double Impact as
its associated interaction. This is an art revision; those mechanics,
coefficients, recipe, drops, durability and current issuing authority are
not modified or certified.

The exact historical optional art overlay maps
`minecraft:iron_ingot` CustomModelData **423200** to
`origins_rpg:signature/stonefist_gauntlets` and restores stock iron ingot
through the exact next threshold, 423201. The unmounted deliverable
retains the same namespaced model key (not a new gameplay alias) and
includes new uniquely named atlas/sprite resources. It carries neither
vanilla assets/override, pack.mcmeta nor a data pack. Do not install it
as a resource pack. A separately reviewed resource-pack merge could
use just the namespaced visual files. It does not automatically bind
the flat GUI icon to the historical 1.21.1 carrier.

The 27 held cuboids form one connected, asymmetric hand with a dark
mineral bed, exposed uneven pale knuckles, a single short chipped
crest, thumb spur, and layered brown wrist. The editable secondary pair
arrangement is for comparison/authoring only, never exported as the
in-hand carrier. The 32 px alpha icon is separate; the studio displays
a 16 px nearest-neighbor check. No real ammunition, striking mechanics,
or construction details are implied.

From the repository root, provide the exact pinned catalog, extracted
approval evidence and archived optional visual overlay:

```sh
python world-zero/art/stonefist_gauntlets.py \
  --catalog stage-ii-catalog.json --archive stage-ii-extracted.json \
  --underlay ORIGINS-Signature-Art-Overlay.zip --out new-editable.zip
TMPDIR=/path/to/named-art-tmp blender -b --python-exit-code 1 \
  --python world-zero/art/render_stonefist_gauntlets.py -- \
  world-zero ORIGINS-Signature-Art-Overlay.zip new-editable.zip new-studio
python world-zero/art/stonefist_sheet.py new-editable.zip new-studio new-sheet.png
```

The Blender review reads both exact Java exports and real UV textures.
The held-scale panel applies the authored display transform in studio
coordinates and shows a neutral 4-pixel reference cube. It is not a
Minecraft pose, graphical client or gameplay check. Tests enforce
deterministic archives, exact historical predicate/carrier, UV and
editable parity, preserved bounds, one connected form and no vanilla
overwrites. The editable ZIP SHA is
`917875bca6ee2f5796319084dae299b9a9332dcecabb63cf966b5701bfa6d8b8`.
