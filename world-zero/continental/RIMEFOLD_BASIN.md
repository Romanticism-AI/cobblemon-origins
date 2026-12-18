# Rimefold Basin

Two dry optional routes break up the narrow Moraine approach west of Stillwing.
The upper trail follows the frost-split calcite benches; its broken boulders lead
toward the high mineral shelf. The lower trail curves past the scoured wash,
lee spruce and the sheltered opening. Players can choose either at both trail
junctions and combine them into a loop. The signed road still stays open.
Mineral and forage scenery is not a resource node, and no wild Pokémon is placed.

The candidate is based on the exact reviewed-six rehearsal. It retains all prior
solid blocks and occupies no previously authored column. Two narrow stubs at
the proven old road edge join the core. Explicit off-route boulders and lee
groves leave both the approach and tread clearance untouched. Spruce foliage
uses persistent native block states. This is a region-only private artifact:
no integration, default world changes, server, rendered visual quality, player
movement or progression validation are implied.

```sh
python -B world-zero/continental/rimefold_basin.py EXACT_SIX_REHEARSAL ARTICUNO_MASK OUT
python -B world-zero/qa/verify_anvil_with_minecraft.py OUT/Rimefold-Basin-Anvil-Audit-Input.zip \
  --server-jar PINNED_MOJANG_1_21_1
```

### Optional native traversal receipt

Vanilla Java 1.21.1 loopback on the pinned six-region host with the one exact
Rimefold region substituted: an ordinary Articuno Adventure profile walked 305
edges outward on the upper trail and returned by 215 different edges on the
lower trail. This test starts from a single disclosed setup placement on the old
west road; it proves both existing road contacts, actual grounded movement and
trail material, zero forced corrections after setup, unchanged profile/gates,
and a clean stop. It is not a full sanctuary hike, a graphical review, or a
Cobblemon encounter. Original native receipt SHA-256:
`885eb73db08b801e8c49bd288368848996e13039ff4b8bfe7fc4b3b25c8acc06`.

Run `world-zero/qa/gameplay/test_rimefold_basin_walk.sh` with the unplayed
prepared six-region fixture, exact Rimefold ZIP, a report destination and
`--accept-eula-for-this-fixture`. Set `ORIGINS_RIMEFOLD_DRY=1` to validate the
exact region and route inputs without starting Java gameplay. The talus is a
distinct optional candidate and is excluded from this receipt.
