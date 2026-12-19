# Stillwing lookout: COURT >

Optional manual plaque on the south face of the original polished-tuff
arcade: backing `(-1190,117,-492)`, exact air at `(-1190,117,-491)`.
The fixture is mounted 0.002 blocks in front of the wall, aimed toward the
lookout. East is to the right when the player faces the plaque. No floor,
wall, support, collision, or sibling sign is changed.

The dormant datapack has two unscheduled functions. The place handler
checks the exact loaded backing and air; a local ownership marker prevents
a second placement. The remove handler requires the exact entity type,
UUID, tag, overworld and position. It does not remove unrelated signs.
The plaque is not composed into either held masonry/paving variant.

Four exact original foot positions each have 80 unobstructed stock glyph
samples on the backing face. The primary reverse eye is centered at 0°
and the geometric projection estimates 3.16 display pixels per glyph stroke
at 1080p and 70° vertical FOV. The 42-step return stays original; the
Minecraft 1.21.1 registry and command parser accepted both commands.
An offline text overlay is a visualization, not evidence of native
entity rendering, lighting or player readability. Leave dormant
pending client validation.

```sh
python -B world-zero/articuno/stillwing_lookout_plaque.py \
  --source EXACT_7995EB60_PRIVATE_REHEARSAL_ZIP \
  --client PINNED_MOJANG_1_21_1_CLIENT_JAR \
  --out NEW_PATH --server-jar PINNED_MOJANG_1_21_1_SERVER_JAR
python -B -m unittest discover -s world-zero/articuno -p 'test_stillwing_lookout_*.py' -v
```

The [native Vanilla lifecycle](../qa/evidence/Stillwing-Lookout-Court-Plaque-Lifecycle-Vanilla.json)
used the identical original court region in the historical 865e fixture.
The ordinary unprivileged client at the disclosed reverse stance received
the exact text display metadata. A blocked face refused placement; two
manual placements left one display; two removals left the unrelated control
display intact. The original backing and air were restored and the server
saved cleanly. This proves runtime guards and packet delivery, not a
native screenshot or a player reading the plaque on screen. It remains
unmounted in the default world.
