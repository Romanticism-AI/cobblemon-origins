# Private Skinning cure intent (unregistered)

The existing dormant Tier I Articuno Artisan recipe, **Frostpine Binding**
(CMD 423246), consumes **one Cured Hide and one Frostpine Timber**. This change
does not add a recipe, new item ID, XP, signature award, shop offer, hunt spawn,
or loot row. It uses the existing quality-free Cured Hide tag and deliberately
does not use or activate the older per-player scoreboard Skinning bridge.

One exact base species is scoped: Frostpine Swinub (F028, Articuno), whose
native spawn identity is already in the project. A native start/ended
callback, vanilla kill, generic outbox payload, guardian receipt, capture, or
managed claim alone is insufficient. Proof needs both:

1. The existing immutable managed encounter, reserved player and staged loot
   claim with exact world/spawn/battle/original specimen/species association.
2. A future trusted server-only reader of a **durable authenticated native
   defeat confirmation** matching those exact identities and loot digest.
   Only a faced, fainted, wild/unowned original from a one-player PvW
   victory qualifies. The future adapter must attest current instance and
   authenticated ownership before persisting. Client input may not choose
   the provider, supply the confirmation, or bring a scoreboard substitute.

One cure intent is persisted once per exact claim and unique native defeat
commit. Native lookup is outside SQLite; the managed claim is rechecked before
the writer commits. An invalid request or failed write does not reserve the
intent or affect loot. Successful reservation never decrements, acknowledges,
rewrites, or rerolls normal loot rights, including an existing empty outcome.
It does not generate anything. Reopen/replay is not a new opportunity.

**Not a playable producer.** Tests exercise SQLite with simulated authoritative
observations. No registered host currently reads this durable proof or performs
native atomic inventory insertion with a corresponding durable commit marker.
Before activation, build and review those boundaries with an actual authenticated
client and fail-closed capacity/rejoin tests; the default factory refuses without
writes. Never derive an item payout from the returned intent alone. There is no
runtime CLI, event listener, patch to drop rates, or default pack change.

Tests: `cd world-zero/wildlife; python3 -m unittest -v test_private_skinning
test_canonical_drop_spawn_ledger test_canonical_drop_redemption`.
