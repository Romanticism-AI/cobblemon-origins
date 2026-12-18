# Slatewake Basin and Driftglass Watch

**Optional Articuno terrain edition.** The valley is between two real Moraine
road shoulders, after the Stillwing arrival. The old road remains open.
A low swale follows sediment and five lee groves; the long ridge takes a
different contour through **Driftglass Watch**, the abandoned shelter from
which high and low meltwater levels could be compared.

The survey watch uses polished andesite piers, deep west slits and an offset
east records recess. Walk between its separated north and south openings
beneath the surviving spruce roof; the broken western eave is deliberately not
a second roof pattern. Water, world magic, building services, mobs, resources,
visible signs, rewards and progression are absent from this edition. Timber
and mineral materials in the terrain carry no resource semantics.

The landform uses fourteen cross sections and four hand-set walks around an
eastern ridge, scoured channel and stepped moraine. The new region keeps all
old blocks, Rimefold's original branches, and 168 original chunk payloads
byte-identical. It adds 49,409 columns, of which 49,224 floors are connected by
the conservative adjacent-walk check. The two existing ties stay reachable
from the Moraine road in the same 21 and 24 steps. New through trips from
old shoulder to old shoulder measure 463 edges low and 635 edges high.
Mojang 1.21.1 decoded the changed region: 397 chunks, 726 sections,
482,994 dry blocks, no game server needed. These tests measure terrain and
clearance: they do not establish graphics quality, actual traversal or hunts.

```sh
PYTHONPATH=world-zero/continental:world-zero/qa:world-zero/platform:world-zero \
  python -B world-zero/continental/slatewake_basin.py \
  EXACT_RIMEFOLD_BASIN_PRIVATE_ZIP EXACT_CONTINENTAL_MASK_GZIP NEW_OUTPUT_DIR
python -B world-zero/qa/verify_anvil_with_minecraft.py \
  NEW_OUTPUT_DIR/Slatewake-Basin-Anvil-Audit.zip --server-jar PINNED_MOJANG_1_21_1
```

The geometry ZIP SHA-256 is
`7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e`.
This replaces the original Rimefold *region artifact* with a strictly additive
edition. It is not a copy of the world and must not be layered over the
separate Rimefold talus variant.
