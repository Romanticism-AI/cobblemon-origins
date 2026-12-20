# F004 Keen Eye — exact private Hunter mark

The Stage II user-approved Pidgey direction includes an individual mark.
The OFF implementation now scopes it to the actual own direct Hunter hit,
exact standard-root active Bond, allowed Normal/Flying affinity, hostile
identity, encounter and clear ray. Only a matching confirmed Quick Attack
can spend it once. Two agreeing current reads are required. No player
target, public target tags, DoT marks, guessed hit or mark transferred to
another actor. Context loss/disconnect/expiry invalidates the mark, not
the cooldown. The private test uses explicit timing/range inputs
(20/40 ticks and 16/4 blocks), not adopted production coefficients.

The typed read-only adapter checks loaded chunk footprint, Minecraft
COLLIDER raycast, actual eye and body positions and canonical role/level;
it still relies on an independently authorized native confirmed-hit host.
It compiled against the pinned rebuilt Minecraft 1.21.1/Fabric/Cobblemon
reference, with all registered hooks absent. The strict Java suite using
the exact pinned rooted catalog passed. No actual native attack, damage
multiplier, callback registration or gameplay was added.

```sh
python3 -B world-zero/wildlife/bond/root_policy/test_pidgey_keen_eye.py --catalog EXACT_STAGE_II
```
