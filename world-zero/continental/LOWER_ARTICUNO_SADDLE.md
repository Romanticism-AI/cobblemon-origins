# Lower Articuno Saddle
This exact standard-baseline candidate fills a broad northern flank of
the lower Articuno approach with valleys and asymmetrical snow/moraine
ridges. It samples the continental 16-block relief scaffold and blends
local seam heights using the existing authored topography. It preserves
each original voxel and permits an explicitly measured dry alternate.
Rooted woods use low broad benches, and no tree, structure, resource
or encounter is placed on an old column. The wet blueprint is not active.
The reduction in one local old-route comparison must not be confused
with a complete campaign route or a verified dungeon shortcut policy.

Three stock-textured offline render passes informed the revision:
the original void is filled, later smoothing softens seam ridges and
wooded low areas replace a barren carpet. Far geometry and the
stylized canopy still need hand refinement and actual client review.
No claim of aesthetic completion, runtime access, ecosystem, or playtest.

```sh
python3 world-zero/qa/terrain_relief_scaffold.py exact-regions.zip exact-mask.json.gz world-zero/continental/continental_layout.json new-relief.json.gz
python3 world-zero/continental/lower_articuno_saddle.py --terrain exact-regions.zip --mask exact-mask.json.gz --guide-file new-relief.json.gz --out new-saddle-review
python3 world-zero/qa/verify_anvil_with_minecraft.py new-saddle-review/Lower-Articuno-Saddle-DO-NOT-INSTALL.zip --server-jar exact-official.jar
```
