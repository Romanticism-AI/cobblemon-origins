# Wickglass Lantern: editable F014 art study

Original voxel model for the exact Stage II Litwick Mage **Relic**
proposal, not the historical Chandelure staff. A squat trapezoidal roof,
square open handle, smoked pane rims and a low copper shutter identify
the lamp. Both main windows reveal the pale candle and lilac flame
instead of substituting an opaque cube. The grip, flame, copper shutter,
glass rims and base are separately grouped in the editable project.

The Java item and Blockbench project use matching exact per-face UVs.
Native editable 16px and 32px inventory icons are drawn separately.
The studio views use the exported voxels/atlas with neutral lights.
They are not Minecraft client shots, held-item review, a released pack,
new issuance, or proof of Shutter Focus mechanics.

```sh
python3 world-zero/art/wickglass_lantern.py --catalog EXACT_STAGE_II_JSON --output NEW_ART.zip
blender -b --python-exit-code 1 --python world-zero/art/render_wickglass_lantern.py -- NEW_ART.zip NEW_REVIEW
```

One amended square-framed 16px draft read as a lantern in both
slots for one unlabelled viewer and as a boot for a second. The first
read motivated its inclusion in the editable source export, not an
install. A separate alternate enlarges the transparent handle loop and
separates the lilac flame from its side panes. Keep the alternate out of
the pack until both silhouette and icon context justify it.
