# Blackglass Hoist · Anchor Gallery bearing

The Level 6 gallery's existing light slot is the scar of a load cable
through a cooled lava ledge. Without an insert, the slot cuts straight
through a flat basalt ceiling. The west mouth and east road seam are real
and separate, but the unbroken ceiling does not explain where the machine
once sat.

The candidate suspends an off-center, broken bearing sleeve immediately
below the existing basalt soffit. One rail continues east toward the
inspection gallery, with small copper clamps rather than a symmetric
ornamental frame. Soot-dark deepslate masonry holds the housing; the
obsidian seat denotes fused volcanic glass where the cable used to pull.
Local tuff repairs and a smooth basalt wear course distinguish the
dismantled machine from the surrounding rock. The opening, original
basalt witness, calcite seam, western road contact, eastern stairs and
both old-road joins stay untouched. There is no working hoist, newly
accessible shaft, lamp, label, loot, progression, or dungeon authority.

| Existing standing feet | New cue first intercepted from standing eyes |
| --- | --- |
| Main approach throat (-1208,101,2065) | Underhung bearing clamp (-1208,105,2052), copper |
| East service approach (-1197,101,2053) | Broken eastern rail clamp (-1202,105,2053), copper |

All 34 additions are bonded to real basalt above. There are no
replacements or removals. Both adjacent shaft columns at (-1210,2050)
and (-1210,2051) remain open through the roof. The proof compares all
local standable positions and reciprocal approach/return accessibility,
and rejects any addition inside the canonical paths' four-block-high
body/jump space, including their immediate horizontal neighbors.
The strict compiler confines the sparse job to existing Moltres
territory; it cannot claim terrain or alter world boundaries.

Run the official region compiler with `--hoist-bearing` and the exact
`--dungeons` bundle. The extra flag is **off by default**. To remove the
candidate, rebuild the same inputs without it; do not patch existing
saves. `Region-Preview-Verification.json` includes the additive checks.
This is coordinates, voxel eye rays and offline export, not native client
lighting, aesthetic approval or a live realm installation.


## Ensayo Vanilla privado del candidato

Compila el mismo archivo de geometría con el parser Anvil oficial, el
runtime privado y el empaquetado de la copia nueva. Sobre esa copia
exacta hay un modo enfocado que rechaza cualquier geometría diferente:

```sh
bash world-zero/qa/gameplay/test_blackglass_bearing.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

Se siguen los mismos 115 bloques del ensayo canónico de Blackglass,
con dos pausas sobre el mismo camino. Se verifican los dos primeros
impactos de la mirada sobre el cobre, la ausencia de esos impactos
al mirar en otra dirección y ambas columnas de luz originales.
El remache oeste se ve en el campo frontal con la cabeza a nivel,
ligeramente por encima de la mira: aparece al entrar en la galería,
no funciona como señal de dirección. Ni el bot ni el render plano
verifican texturas, exposición, combate o calidad gráfica del cliente.
