# Managed encounter ledger (disabled, offline storage contract)

An eligible managed spawn receives a server-supplied random encounter ID, separate
from the original Pokémon and native battle IDs. Reopening preserves the exact
world/specimen/realm/family binding. One PvW battle/participant may reserve it.
Result comparison uses the existing evidence gate and only accepts the exact
reserved binding. Consumption and outbox staging share a SQLite transaction,
including empty results; retries cannot change the policy, recipient or items.
Abandoned reservations are fail-closed and are not recycled by this module.

Test: `python world-zero/wildlife/test_canonical_drop_spawn_ledger.py`. The public
entry point remains off. Operations are unregistered storage primitives; this
code does not authenticate callbacks, approve loot tables, write game inventory,
or provide a battle restart replay. Mock UUIDs in tests are not native evidence.

Managed delivery will not lease or acknowledge a generic/orphaned outbox row.
Consumption refuses to adopt an unlinked row from an earlier run, even with
identical bytes. Nor can it recreate a missing row for a consumed encounter.
