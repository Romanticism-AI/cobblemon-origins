# Ashen Crown · Collapsed lava-tube roof

At the end of Kilnward Switchbacks, the canonical road climbs to a
basalt shoulder and turns toward the old front sill, while the higher
dry return sits south at a separate contact. The bare gap between them
made the capstone entrance look like a detached causeway, not an access
cut through a collapsed volcanic summit.

This candidate is one hand-sectioned roof slab fallen beside the real
mouth, not a second gate or an object placed on the road. Its steep,
offset basalt hinge faces the entrance; the plate folds down and fans
away into a low ash-coated runout. Short broken obsidian faces show
where the outer skin chilled; tuff and thin terracotta below represent
buried ash, not fire, lava, or lighting. No ruin was added: the exposed
geological shape itself gives the route a distinct landmark.

| Original feet | Geometric first hit on the added rock |
| --- | --- |
| Approach crest (100,162,2150), looking east | Fracture (108,161,2148), obsidian, 14.0° north of east and 14.4° below level |
| Old front contact (106,161,2144) | Broken hinge (109,164,2146), obsidian, framed from the side |

It adds 2,658 dry blocks in 153 entirely unowned Moltres columns and
preserves every previous block, room, reward, light well and technical
anchor. The slab meets the old volcanic mass along 79 solid voxel
contacts. The old local walk graph retains its 1,155 reached cells and
distances; main and return routes preserve their swept body/headroom.
All torches, tasks, creatures, quests, egg state and realm authority
remain as before. There is no added climb or alternate path, heat,
moving lava, extra fight or harvest.

To build an uninstalled candidate, pass `--ashen-crown-collapse` to the
standard region builder with the exact canonical dungeon set. Without
the flag it is absent. Do not apply it to an existing save. The exact
Anvil delta and flat before/after voxel views are review evidence only,
not graphical Minecraft lighting or live dungeon validation.


## Prueba enfocada en Minecraft

La copia privada exacta y verificada por el parser nativo se prueba
sin cambiar el pack general:

```sh
bash world-zero/qa/gameplay/test_ashen_crown_collapse.sh REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture
```

Una preparación en el hito original permite seguir la ruta real a
Crown Survey, luego tomar el ramal interior existente hasta la salida
independiente del borde y volver al mismo hito. Se conserva la subida
por escalones de un bloque, no se autoriza un desafío ni se toca el
nivel, y no se visita Egg Observatory. Los dos puntos de observación
distinguen la cara de obsidiana del fondo y dejan de apuntar al
bloque al apartar la mirada. Son pruebas de geometría y de movimiento
nativo, no de render gráfico ni de combate.
