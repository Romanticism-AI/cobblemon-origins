# Stillwing Sanctuary | Articuno arrival and respawn

This is hand-built art for the one opening sanctuary. It does not replace territory,
spawns, dungeon logic, or the design of Zapdos and Moltres. It does not copy a
previous Quebrada Ciega or 0.15 world.

## Authoring contract

- The terrain caller owns the realm topology, spawn orientation and journey outside
  the sanctuary. The art module writes only x143–175/z96–130 and tops out at Y133.
- The agreed feet-level respawn is **(158, 112, 116)**. The full-block apron is at
  Y111 with a dry 5×5 and clear Y112–115. The combined terrain uses first gaze east
  toward the ice aperture; it is not a fixed camera control.
- The west approach enters at (143, 112, 113). The south departure exits at
  (159, 112, 130), off the altar's axis. A pale and patinated copper floor inlay
  points to that lane without cutting into the walkable floor.
- **Keeper's Store** (151,112,106), **Hearth & Bell** (154,112,120), and **Trail
  Desk** (164,112,126) are walkable service points. Props do not implement NPC
  behavior, repeatable recovery loot or economy.

The north crown is deliberately higher and wider than the south section. The
wing outline is created in the built elevations; narrow actual cut-through slots
break the edge. Ashlar carries the load, dark slate caps the wind hood, rain-cut
stone roughens the base, ice is confined to the raised east recess, and spruce
and amber lamps identify sheltered places people use. Every player-facing name
in this art module and the matching terrain metadata is in English.

## Verification and acceptance

Run from the repository root:

    python3 world-zero/sanctuary_art.py

The local check covers a flat and rough terrain input, both connected entrances,
all three service pads, a dry 5×5 safe spawn, legal footprint, and height limit.
Actual authored terrain must be integrated and tested independently, including
the path below the sanctuary. Look from the last approach turn, default respawn
gaze, same yaw with level pitch, warm service recess, departure and reverse
approach. The internal flat-voxel visual reference establishes silhouette,
circulation and visible color balance, not first-person Minecraft quality. Before
player release, check vanilla texture and light, fog/visibility, entry collision,
service furniture and respawn/exit under the Minecraft client in a fresh test save.
