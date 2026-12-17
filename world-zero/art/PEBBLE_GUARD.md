# Pebble Guard — F001 art candidate

This non-installable design candidate uses the stone-shield identity
`geodude_shield` / **Pebble Guard** already in `content/equipment.tsv`
on the Stage II design branch (a688c95). That historic row is not live
authority: do not carry over its class, profession, evolution, materials or
effects. The later F001 Stage II registry names **Guardian**. This candidate
adds no gameplay design, item number, grant, override or integration.

The shape is a compressed quarry slab with a left-heavy shoulder and a
three-step chipped keel. Broken pale mineral seams cross the front on
different depth planes rather than decorating a rectangle. The reverse has
two dark wood braces, small bronze rivets and a raised leather loop with real
clearance. There are no recognizable Pokémon facial features or vanilla
shield silhouette.

```sh
python world-zero/art/pebble_guard.py --out /tmp/Pebble-Guard-Art
(cd world-zero/art && python -m unittest test_pebble_guard)
```

Requires Pillow. Open `pebble_guard.bbmodel` as an editable Java Block/Item
project in Blockbench; the material PNG is embedded. The separately exported
game model references the same external atlas in the documented asset
hierarchy. The export deliberately has no `pack.mcmeta`, stock model
predicate, CustomModelData assignment or behavior files. It should not be
copied into a running resource pack as approved equipment.

The tests compare editable/exported geometry and all six-face UVs, check
embedded/standalone PNG identity, resolve texture paths, and verify that no
mount, override or award is exported. No in-Minecraft art or held pose review
has been performed. In particular, block stance/left-hand clipping remain
open, and the output contains no blocking pose mapping.
