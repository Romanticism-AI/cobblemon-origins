# Optional Slagveil Prospect: open workbench

Small alternative for the exact original Slagveil package
`6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f`.
It does not replace the original or its evidence. At the signed west
approach, cut out the opaque waist-high-to-overhead part of the old new
pier, retain an offset broken header, and let a recessed bench and dry
trough show work rather than present a large blank front. The original
copper-index and obsidian-reach sightlines at their exact signed stations
are unaffected. Expose a short oblique basalt/blackstone layer across the
orange eastern slip without increasing wall heights.

The variant has the same footprint and signed columns, intact original
Emberwell/Blackglass/Ashen and both witnesses, and no new progression
shortcut. Exact diff: 14 added, 16 removed, 106 replaced blocks (103
existing caps change color/material only); 205 of 210 native region
packets stayed byte-identical. Changes are limited to Slagveil-only
columns. The new low approach gaze from (-699,132,2229) used to hit the
outer pier (-691,133,2221); now it first hits the inner workbench
(-689,133,2219). Confirmed by exact encoded/decoded Anvil, not in-game
graphics or runtime. Both ZIP products are deterministic across builds.

```sh
python world-zero/continental/slagveil_open_bench.py Eight-Fields-Terrain.zip \
  Slagveil-Ravine-Private.zip unused-open-bench-dir
blender -b --python-exit-code 1 --python world-zero/art/slagveil_eyes.py -- \
  world-zero Slagveil-Open-Bench-Private.zip unused-render-dir --bench-comparison
```

The same camera arguments work on the original for a matched comparison.
The renderer uses actual exposed unit faces, representative material
colors and studio lighting; it is not a Minecraft screenshot.
