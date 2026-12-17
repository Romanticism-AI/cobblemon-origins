# Rift Scepter / Spatial Anchor · F007

This is editable Minecraft/Blockbench art for the reviewed Abra Mage
identity, not a new weapon ability or a statement that Spatial Anchor
works in-game. A dark ash grip holds a worn bronze split mount; one jaw
sits farther back than the other and the purple prism floats in the
open center. Its materials read as an instrument rather than a staff
with a Pokémon face. The 32-pixel sprite keeps that gap and a warm rim
instead of using a screenshot or recoloring a stick.

```sh
python3 world-zero/art/rift_scepter.py --catalog STAGE_II.json --out Rift-Scepter-Art-Candidate.zip
python3 -m unittest discover -s world-zero/art -p test_rift_scepter.py
```

The editable model embeds its texture; the separate Java item model and
inventory sprite keep the original editable-facing UVs and art. No
`pack.mcmeta`, registry number, override, recipe, award or effects are
exported. Actual first-person clipping and held readability in the
matching Java client remain untested.


To review the same mesh and pixel atlas from the front and rear, without
a game account, use Blender 4.x in its offline renderer:

```sh
blender --background --factory-startup --python art/render_rift_scepter.py -- \
  Rift-Scepter-Art-Candidate.zip NEW_PREVIEW_DIRECTORY
```

Run from `world-zero`. This preview exposes the actual relief and open
aperture; its lights and camera are studio conditions, not Minecraft.
