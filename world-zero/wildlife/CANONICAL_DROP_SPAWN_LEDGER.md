# Managed encounter ledger (disabled, offline storage contract)

An eligible managed spawn receives a server-supplied random encounter ID, separate
from the original Pokémon and native battle IDs. Reopening preserves the exact
world/specimen/realm/family binding. One PvW battle/participant may reserve it.
Result comparison uses the existing evidence gate and only accepts the exact
reserved binding. Consumption and outbox staging share a SQLite transaction,
including empty results; retries cannot change the policy, recipient or items.
A future native host can release one final unpaid PvW result without discarding
the original Pokémon. It must resolve the same live, unowned, standard original
in the same world, verify the exact enrolled player's withdrawal or defeat and
prove that the native battle ended and the original is free of battle. A bare
timer, disconnect, capture, despawn or server restart does not release anything.
The release records the old battle as retired and clears that exact unpaid
reservation in one transaction. The retired ID cannot be reserved even on
another specimen. A newer fight can pay only under its own original reservation;
late repeats of the old end cannot clear it. A staged result, including an empty
roll, cannot be changed into an unpaid release.

Test: `python world-zero/wildlife/test_canonical_drop_spawn_ledger.py`. The public
entry point remains off. Operations are unregistered storage primitives; this
code does not authenticate callbacks, approve loot tables, write game inventory,
or provide a battle restart replay. Mock UUIDs in tests are not native evidence.

Managed delivery will not lease or acknowledge a generic/orphaned outbox row.
Consumption refuses to adopt an unlinked row from an earlier run, even with
identical bytes. Nor can it recreate a missing row for a consumed encounter.

The synthetic tests also cover overlapping writers, reopening, and a true SQLite
rollback between recording the unpaid result and releasing the old reservation.
No native observer supplies the new result in this change.
