# Stillwing | Courtyard identity + starter kit art

The independent pass refines only the first playable Articuno sanctuary. It
does not change the canonical respawn, the other realms, progression, shops,
drops, or old 0.15 / Quebrada Ciega terrain.

## Court identity

- Hand-laid dark stone courses, pale stone turns and cool oxide inlays replace
  parts of the uniform court. The dry 5×5 platform keeps the original
  non-slippery full blocks. No furniture occupies either route centerline.
- Low benches join service wings to the floor, with one recessed stone memory
  ledge, protected packed-ice runnel and snow settling below the north wing.
- The **South Release** view has two actual, non-mirrored shoulders: a lower
  marked stone seat and taller natural ice-bearing moraine. The additions are
  x154–156/z136–140 and x167–170/z137–141, clear of the descent. They provide
  foreground framing, not a claim that the full distant kingdom is built.

## Starter assets

| English item | Stable ID | Minecraft 1.21.1 base | CMD |
| --- | --- | --- | --- |
| Stillwing Hand Axe | stillwing_hand_axe | wooden_axe | 423210 |
| Frostpine Timber | frostpine_timber | stick | 423211 |
| Stillwing Repair Kit | stillwing_repair_kit | paper | 423212 |

Install Pillow into a dedicated development environment if unavailable. Build
from the repository root:

    python3 world-zero/articuno/build_starter_art.py --output build/stillwing-starter-art

If the same client has the older ORIGINS Models resource pack, preserve its
model predicates by additionally supplying its exact pack file:

    python3 world-zero/articuno/build_starter_art.py --output build/stillwing-starter-art --legacy-base /path/to/ORIGINS-Models.zip

The generated **ORIGINS-Stillwing-Starter-Pack.zip** uses 3D models in Java
1.21.1. Add it above the base resource pack if generated with that matching
base. Do not put it in datapacks. Match actual gameplay receipts by the CMD
table. Art changes appearance only. The axes depict a stylized gathering tool,
not a real-life design or fabrication guide.
**ORIGINS-Stillwing-Starter-Blockbench.zip** contains three native Java model
projects with embedded material atlas, named editable cube groups and
transparent 32px inventory sprites. In Blockbench use File → Open Model after
extracting. The standalone sprites are also useful for documentation.

## What was verified

- Exact predecessor Stillwing terrain, generated before and after with the
  same camera poses; no changes to spawn coordinates or routing metadata.
- Terrain suite, 25 spawn cells and the conservative 3-checkpoint no-jump
  voxel audit passed. Minecraft Java 1.21.1 datapack export succeeded.
- Each starter item verified in both a standalone build and an older
  ORIGINS-base overlay; legacy and adjacent CMD selections remain unchanged,
  all model/state references and texture UVs reconcile, and the Blockbench
  source contains the same geometry as the client JSON.
- This does not certify Minecraft or Blockbench runtime. First-person grip,
  model opening in the editor, client palette/light and multiplayer
  readability must still be checked; no EULA was accepted for this work.
