# Stillwing Sidestep Drill (private, OFF)

A separated Rogue movement exercise, not an approved class kit or a
change to Incision Drill, Cobblemon, Bond, stats, skills or progression.
It has no attacks, targets, invulnerability, damage modification,
inventory writes or XP.

A private operator can arm the optional pack only with canonical Arrival
and Class enabled and the exact reviewed Stillwing court present. Stand
on its center within 0.12 blocks, in Adventure, grounded, alive, with
canonical Articuno home and class profile, and outside arrival
protection. A Rogue can use `/trigger owst_use set 1` for a one-block
left sidestep, or `set 2` for right. Direction is relative to facing,
ignores pitch, and never requires a threat, Pokémon or battle. Any
other class receives an explicit refusal. `set 3` reports the last
accepted distance (hundredths of a block) and remaining cooldown ticks.
Only actual successful movement starts the private 100-tick cooldown.

The swept half width is 0.37 blocks, larger than the player half width
(0.30) plus half the 0.125-block sample spacing (0.0625). This covers
the continuous stationary-height body between samples, including diagonal
directions. At every sample the center and all four corners must have
loaded polished-andesite support and exact air at feet, body and head.
The entire envelope stays inside the reviewed 3×3; it cannot cross a
wall, open gap or room edge. Failure changes neither position nor
cooldown. This is a short controlled movement trial, not combat balance.

```sh
python world-zero/combat/private_rogue_sidestep.py EXACT_ARRIVAL_PROOF.json SIDESTEP.zip
ORIGINS_ARRIVAL_PROOF=EXACT_ARRIVAL_PROOF.json python -m unittest discover \
  -s world-zero/combat -p test_private_rogue_sidestep.py
```

With authorization for a disposable private test:

```sh
bash world-zero/qa/gameplay/test_rogue_sidestep.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar EXACT_ARRIVAL_PROOF.json --accept-eula-for-this-fixture
```

The targeted native test adopts Rogue and Warrior through the normal menu;
puts a temporary head wall and then a floor gap in the already armed
fixture; restores both exact blocks; and checks no movement or cooldown
for either denial or the wrong role. It measures both real lateral
endpoints in the client and on the server, rejects an early recast and
waits for server ticks before the opposite direction. The operator
positions the test clients, not the actual sidestep itself. No Minecraft
account/Cobblemon proof is implied.

The reviewed Vanilla fixture passed: exact server/client displacement
was 1.0 block in each direction. A head wall, a missing floor block, and
a Warrior all failed without cooldown or movement. After a genuine cast,
a premature opposite request was denied until the cooldown naturally
reached zero. Both endpoints remained grounded without lateral drift,
added status effects, or the entity invulnerability flag. No XP was
issued; the disposable scenario disarmed and stopped cleanly.

The optional `--frostpine-field` version uses the same one-block input
from the independently signed Frostpine drill pad, not from a broader
zone. It preserves the prior court archive, starts OFF, and changes
neither recovery nor movement distance. The [Vanilla field replay](../qa/evidence/Frostpine-Rogue-Sidestep-Vanilla.json)
observed both one-block directions, denial on a head obstruction, floor gap,
wrong role and early repeat, and no lateral drift or XP. Physical fixture
placements are disclosed; the skill uses only the ordinary trigger. No
clients authenticated to Cobblemon in this private run.
