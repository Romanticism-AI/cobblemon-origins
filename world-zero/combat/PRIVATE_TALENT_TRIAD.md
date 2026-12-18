# One private training pack for three talent pairs

Three independent Level 2 packs previously replaced the same Frostpine
drills package. Co-installing them can silently override a class or its
damage rules. This deterministic builder merges Warrior Front Guard,
Hunter Aim and Mage Focus into **one** optional replacement. Each role's
existing private effect code is unchanged. The effects still require
that role, an actual earned choice, the scoped baked Frostpine lane, and
its own explicit gate. The three gates are OFF on load and reset by the
shared drill disarm.

The compiler does not choose a branch, grant a point, change drop/XP
rules, broaden a target, change the trace, or add a native Pokémon target.
The common damage function only adds two class/branch-restricted cases
for the same original inert, lootless training husk. A class module that
changes a different role, rewrites a stock authority line, or adds an
unknown shared effect is rejected. This combined candidate has its own private native rehearsal. It does not
inherit the independent Mage receipt or settle the balance of active talents.

```sh
python3 world-zero/combat/private_talent_triad.py --proof Frostpine-Hollow-Proof.json \
  --job Frostpine-Hollow-Sparse-Job.json --out Private-Talent-Triad-OFF.zip
```

This package replaces the exact base training pack on an isolated copy.
Never co-install it with its individual variants or the normal training
pack. Deterministic and isolation tests passed. The official 1.21.1
registry/command parser inspected the combined private pack with the
canonical companions: 2,993 functions and 152,122 lines, zero rejects,
without launching a Minecraft server. Exact ZIP SHA-256:
`4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d`.

## Exact private native rehearsal

Run `world-zero/qa/gameplay/test_talent_triad.sh REHEARSAL_ZIP TRIAD_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture`
only for an authorized disposable Vanilla Java 1.21.1 loopback fixture.
It checks the exact hosted rehearsal (`865e134a…`), candidate and drills
pack being replaced. The candidate is refused outside the exclusive scope.

- [V1 failed receipt](evidence/talent-triad-native-v1.json), SHA-256
  `c76df158c04c49eff030a802dc57bb0a59c66cf79154b82bfa2e0c48d064f6a5`.
  Parking all players at the sanctuary unloaded the arena before Hunter's
  geometry witness. Clean stop; no combined pass.
- [V2 passed receipt](evidence/talent-triad-native-v2.json), SHA-256
  `52b9c18a041e2f5488698892694e84e226ef6eb1c5b70b16c9ef6862340a70b4`.
  An ordinary player stayed outside the receiver at the existing grounded
  approach with no force-loaded chunks. Every HP read required the real
  scoped Husk within 0.20 blocks of the audited position.

Three unprivileged Vanilla players earned and spent one point each after
the actual first-service **approach**, not full payment. Warrior Resistance
lasted 40 ticks OFF and 60 with A. Hunter A and Mage B each did 4.92 observed
damage at their own stance; cross-stance attempts did zero with all three
gates armed. Disarming Mage left the other gates armed, then cleanup
disarmed all three. Class ledgers, inventories and player HP were unchanged
during these effects. Operator waypoints were used. This does not verify
Microsoft authentication, Cobblemon, talent balance or the recipe book.
