# Emberwell Cistern Throat: optional dry passage study

The matched exact-texture arrival confirms that the existing Firecrest
already signals Moltres: head and both raised tips are visible from the
signed arrival and forecourt. It also reveals a separate weakness: the
far-wall silhouette still reads against empty sky behind its open base.
This deliberately does not rebuild the altar or paint that void over.

The figure was retained and the western approach to Cistern Outwash was
chosen instead. Before, the narrow lane rounds the well and meets a plain
drop in pale rock, without any visual distinction between the downward
road and the outside edge. The small quarried spill cheek, tapering and
breaking downhill, caps that outside edge in basalt, tuff, and sparse
weathered copper marks. In the turn's matched view, the copper opening
reads before the bend; the old path continues past it on the left. The
outer stepped masonry suggests erosion and a dry overflow function,
not a gate or a flooded cistern. The branch has no new traversable area,
collision route, resource, placement permission, quest, or water change.

The exact ten-field source is unchanged. The sole alternative contains
143 voxels in 24 previously empty columns, attached at 22 actual bank
faces. The exposed inlet and the upper quarry check read from the old
west turn; those exact landmark blocks do not exist in the baseline.
The full assembly preserves every old block, the exact distance of all
34,383 previously reachable feet, the five-by-five spawn with four-block
headroom, existing desks and east/west road links, and all six originally
signed Firecrest rays. Only two existing region packets are rewritten,
with all older blocks preserved.

The matched studio views use exact official stock textures, identical
camera, lens and illumination. The first pair is genuinely horizontal
at the existing arrival yaw, and shows little change by design. The
branch pair shows the distinct crop where the bend changes. Neither is
a Minecraft framebuffer, user approval, or a claim that safety changes.

From `world-zero`:
```sh
PYTHONPATH=.:continental:qa:platform python continental/emberwell_cistern_throat.py TEN_GEOMETRY NEW_OUT
blender -b -t 3 --python-exit-code 7 --python art/render_emberwell_cistern_throat.py -- \
  TEN_GEOMETRY NEW_OUT/Emberwell-Cistern-Throat-Private.zip OFFICIAL_CLIENT_BYTES NEW_VIEWS
```
