# Articuno starter ecology: two optional Frostpine beds

These are two new private OFF habitat definitions on the existing exact
ten-field Frostpine Woodland, not a new map overlay, sanctuary edit, or
population release. They give the east calcite bank and the western snow
ridge different reasons to branch from the old woodland circuit.

| Band | Lane | From Stillwing | Exact dry observation |
| --- | --- | --- | --- |
| L1 | **East Hollow Calcite Bench**, Cleffa (F011, Fairy, Guardian) | 165 geometry edges | Bed (-1237,106,-448), stand (-1243,105,-448). 6.004-block clear eye line; 13-edge withdrawal to High Shoulder. |
| L2 | **Frostpine Echo Ledge**, Chingling (F010, Psychic, Priest) | 294 edges | Bed (-1357,111,-384), stand (-1352,110,-384). 5.005-block clear eye line; two dry steps to Ridge Traverse. |
| L3 | **Frostpine Hollow**, original Swinub | 165 edges | Existing specimen definition and footprint unchanged. |
| L4/L6 | **Kettlecut Reach**, Hoothoot/Bergmite | separate middle band | Their exact beds and runtime authority remain separate. |

The L1 eastern bench is pale calcite rather than ice or timber, suited
to the small Fairy species' mountain-rock theme. Chingling's sound
motif suits an exposed snow perch higher along the glacial ridge; this
is ecological placement, not implementation of sound, magic or class
mechanics. Both roles are user-approved Stage II entries. The pinned 1.8.4
registry provides the exact species types and nominal hitboxes.

Each new bed has nine identical materials and 27 free blocks. Exact
rational voxel tracing, rather than floating-point samples, checks both
eye lines. The near stand is off trail; the signed withdrawal connects
without consuming the existing trail. The combined footprint and
withdrawal stays at least 29/62 blocks from fishing, 30/62 from Pith,
8/57 from Timber (including its reserve turnout), and 20/62 from Swinub
reservations. Kettlecut's signed sites are at least 926/990 blocks away.
Timber remains at the same three signed work faces (169/199/228 edges).
The five conditional water sources were used only as exclusion evidence;
this does not plant, flood, edit or test the fishing/Pith runtime.

The private one-shot template allows only issued Articuno Adventure
actors with explicit operator and actor opt-in, canonical admission,
real feet/profile gates and free spawn bed. Cleffa is pinned to a level-1
specimen for a level-1–3 profile and Chingling to level 2 for level-2–3.
These are optional alternatives; crossing the early paths grants neither
XP nor a prerequisite and imposes no new class or travel gate. No automatic
natural spawning, capture permission, attacks, loot, item or world mutation.

Compile using the exact inputs, out of every normal install:
```sh
TMPDIR="$NAMED_WORKSPACE_TMP" python world-zero/wildlife/frostpine_starter_habitats.py \
  --ten "$TEN_FIELD_TERRAIN" --woodland "$FROSTPINE_WOODLAND_PROOF" \
  --wet "$EXACT_MELTWATER_FIXTURE" --catalog "$STAGE_II_CATALOG" \
  --mod "$COBBLEMON_FABRIC_1_8_4_JAR" --output NEW_PRIVATE_DIRECTORY \
  --private-proposal-only
```

The generated coverage JSON exposes the same habitat keys as the Cistern
Outwash audit. DO-NOT-INSTALL surrogates have no runtime hooks, and a
vanilla parser pass is not a Cobblemon spawn or live player observation.
