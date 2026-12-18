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
unknown shared effect is rejected. This combined candidate has not been
run with players. It does not inherit the independent Mage native receipt
or settle the design/balance of active class talents.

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
