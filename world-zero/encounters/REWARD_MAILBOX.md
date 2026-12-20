# Private dungeon reward mailbox (fixture only)

The encounter scheduler records one outbox entry per qualified player, not
one shared item grant. The optional Python `Mailbox` is an explicit
SQLite fixture sink: it deposits an immutable envelope in the correct
owner and world mailbox, and acknowledges the outbox entry in the same
write transaction. A partial attempt or rollback cannot leave only the
mail or only the acknowledgment. The existing loot rates, profession
balances, native items, and production reward world are not changed.

The sink only accepts an explicitly approved fixture plan keyed by exact
world, dungeon and versioned symbolic policy ID. Plans cannot change under
the same scope after the first reviewed registration. Both policies and
lines must use `fixture:` IDs; Minecraft item names cannot be adopted as
a bypass. In addition to a complete run, each envelope requires its own
qualified participant, settled spatial return, and the recorded native
victory. A level-10 envelope also requires the egg ritual and that
player's egg witness. Those bindings survive a restart.

Workers use bounded batches. A pending row with no approved policy or a
worker still holding an unexpired lease is not eligible for a mailbox
batch; neither delays independent eligible rows. Existing delivery
receipts are not adopted or reissued. Readback is a bounded owner/world
query with a sequence cursor; the owner is a trusted identity in the
isolated fixture, not a public username argument.

```sh
python3 -B world-zero/encounters/test_reward_mailbox.py
```

No server, credentials, Cobblemon callbacks, client packets, withdrawal,
inventory delivery, or faction effects are enabled. The tests exercise
the real isolated scheduler and SQLite mailbox against synthetic resolved
guardian/return events, not authenticated player victories.

An already accepted independent physical return survives departure while
the other members finish. It retains that player's qualified proof, not
their connection or active seat. The previous victory and where applicable
egg witness still qualify the player; an unreturned departing member or
a cross-run/orphan witness cannot substitute. No envelope posts before
the entire remaining eligible cohort has its independently accepted returns.
The original minimum for capstone ownership stays two. This is tested against
the isolated database, including restart and exact-once mailbox and
ownership settlement; it is not native receipt delivery.
