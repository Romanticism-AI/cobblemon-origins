# Cinderseed Apron — private terrain candidate, OFF

A contiguous field west of Emberwell. The old road still wins for travel;
the new road is a reason to leave it, not a bypass. From the northern entry
the trail dips to the dry **Quarry Draw**, while a separate spur climbs to
the clay rooting beds of **Thyme Lee**. Quarry Draw rises to the old southern
road. Proposed activities are Level 2 Miner tuff sorting and Level 2
Herbalist Cinder Thyme for a first Cook smoke-salt broth. No job or recipe
is implemented here.

- Adds 4,109 irregular Moltres columns and 34,374 blocks. No previous
  occupied column, block, or road changed. 4,018 new columns connect to the
  cardinal walking graph.
- From Emberwell: north (-917,97,708) at 56 edges and south
  (-925,100,728) at 86. The initially surveyed north mouth touched two
  same-height old road columns; the adjusted collar avoids a third seam.
- Exactly two old contacts in the cardinal grade/headspace graph. The old
  north–south shortest path is 32 edges; the interior minimum is 134,
  whereas the authored quarry approach/trail/egress totals 204. The thyme
  spur is a distinct 24-edge return-to-trail visit.
- An additional conservative guard checks every new surface against old tops
  within five horizontal blocks and three elevation blocks. Only old
  positions in the two small collars qualify. This does not simulate
  sprint-jumps, falls, diagonal collisions, or discovery in-game.
- Both player-height stock-texture views follow exact first-solid-block
  witnesses. These are Blender previews, not client screenshots.

Run from World Zero: set PYTHONPATH=.:continental:qa:platform and call
continental/cinderseed_apron.py with the exact Broad Three Fields dry ZIP,
realm mask, and a new output directory. The audit ZIP is checked by
qa/verify_anvil_with_minecraft.py with the pinned Mojang Java 21 bundle
offline. The optional renderer art/render_cinderseed_apron.py additionally
needs Blender and the stock 1.21.1 client JAR as a local texture source.

The output contains only two changed native region members and evidence.
No save, packs, nodes, spawning, rewards, or authority changes. Do not
install as a default.

## Rooted visual study (separate, OFF)

Pass --rooted to export the study instead of the original. Its 3,943 talus
blocks extend existing basalt/blackstone columns downward, never sideways or
through historic gaps. Three grounded branch stems support 12 connected,
persistent native spruce-leaf blocks next to the clay. They are decorative
scrub, not Cinder Thyme. The exact old and prior candidate states, footprint,
signed routes, 134-edge interior minimum, all existing near-gap columns, and
both camera rays are preserved. Nine previously walkable incidental tops are
vegetation in the study; neither signed route changes.

Use the matching two player-height stock previews for visual comparison.
The Thyme Lee scrub reads without blocking the clay witness. The quarry
still reveals the larger perimeter gap; the study does not join or hide
it, and is not visually ready. No Minecraft process was launched for it.

## Bedrock apron study (separate, OFF)

Pass both --rooted and --bedrock to add the deep western buttresses. The
original near-shore talus did not cover the gap in either directional stock
view. The openings include rays that travel 25–65 blocks through air and,
in part, beneath occupied old terrain that cannot be altered. The new
study instead extends two distant existing shoulders vertically into
presently empty material below the candidate. 28,029 additive blocks
continue from 309 existing candidate columns; 154 reach native bedrock.
It does not add new horizontal footprint, fill an old column, change any
surface height, or add a step/short-hop surface within the audited
envelope. The full cardinal-distance map, signed approaches, and 51
near-gap old columns are identical to the prior rooted study.

Same-camera stock comparisons show a narrower Quarry Draw opening and a
larger reduction in the Thyme Lee opening. The quarry still has a strip
of visible background, and both render views show steep underside faces.
Do not claim that the continent is visually continuous or that actual
jump/fall physics were tested. Keep this optional and uninstalled.
