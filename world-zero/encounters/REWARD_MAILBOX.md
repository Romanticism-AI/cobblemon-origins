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

### Shared worker reward fence (fixture only)

Both the manual outbox lease and the transaction-only mailbox now read
the same finished run, approved policy identity, recorded guardian
victory, qualified owner, and exact settled personal return. A capstone
entry also requires that person's witness of the same sealed ritual.
The worker cannot lease a reward at a tick before the run's settled
observation horizon. A pending naked queue row, missing or cross-run
proof, or broken owner/egg provenance is not a grant.

An acknowledgment requires a lease acquired against that verified
horizon, not just a known receipt ID. An existing delivered receipt
continues to return the same success for its original immutable
acknowledgment. Older pending entries and lease deadlines are retained,
but the migration cannot infer when an earlier worker acquired a lease.
Those entries must be re-leased after the old deadline, under the same
existing receipt ID and verified evidence. The mailbox does not use
an external lease: its existing atomic deposit/acknowledgment path still
confers exactly one symbolic fixture envelope.

`python3 -B world-zero/encounters/test_reward_worker_fence.py` exercises
the staged guardian inbox through the actual scheduler, sealed capstone
and worker after restart. The native fixture receipt bytes and format do
not change. There is no inventory delivery, world/authentication adapter,
actual Cobblemon battle or faction reward effect in these tests.

### Exact raw-worker lease attempt

The private raw worker probe now returns `WorkerLease`. Its `payload`
is the stable receipt, run, player and policy; its distinct `token`
belongs to that one dispatch attempt and is saved atomically with the
lease. Use the full handle and the observed worker time for
`acknowledge(lease, fixture_delivery, now=…)`. A bare receipt can only
confirm existing delivered history. An expired handle, past/future
clock outside its own lease window, wrong run/owner/policy or older
token cannot acknowledge pending or newly re-leased work. Retained
legacy lease deadlines are preserved, but active old handles without
this token must expire and re-enter the queue normally.

The fixture mailbox still posts and closes work in one transaction
when no current lease blocks it. Its durable commits clear the token;
historical receipts and delivery identifiers are unchanged. A future
external sink must be idempotent on the stable receipt independently
of this fixture commit fence. This adds no live grant or integration.

Pending worker claims, acknowledgments and mailbox dispatch use the same
native binding/return chronology as milestone admission and faction
ownership: a missing anchor or completion outside the signed run window
withholds the pending receipt without changing it. Restoring verified
lineage makes that same receipt eligible again; already committed historic
delivery IDs are still read-only. An egg, guardian victory and personal
return cannot share a single evidence ID.

### Closed withdrawal and independent saved-record handoff

The symbolic mailbox now exposes a separate fixture intent ledger.
A receipt must match the original committed mailbox bytes, approved
symbolic policy and exact original personal victory/return/egg proof
chain before a withdrawal intent is reserved. The intent binds owner,
world/deployment, run, receipt, exact payload digest, native capacity
fingerprint and the independently expected current save generation.
One owner/deployment has at most one pending reservation. Restart
preserves it; a second request cannot leap ahead or manufacture a
different recipient, policy, payload or generation.

A distinct private save-reader key authenticates the exact acknowledgement
wire. The native **offline fixture** reader in
`wildlife/native/drop_save/DungeonMailboxSaveReceipt.java` uses the
existing same-record Fabric/NBT verifier to recover only the independently
expected exact compressed scratch bytes, owner/deployment, generation
and final receipt/intent/payload marker. It refuses old bytes and
mismatched markers. The pinned native fixture test signs this wire
after abrupt-child scratch publication, and Python independently
checks its fields/MAC. The withdrawal ledger commits the saved
generation checkpoint and acknowledgement in one SQLite transaction;
a retry returns the same immutable proof and does not begin a second
withdrawal. A simulated rollback between those writes retains the
original pending intent/checkpoint.

This does not map symbolic plans to native Minecraft items, supply
production keys, authenticate a player, write or read any player's
real data, or prove the real Minecraft save callback durable. A future
native host must implement the approved material mapping, capacity and
same-record paid mutation, provide its independently expected save
generation/read-after-fsync and never adopt an older fallback. Until
then a pending intent is intentionally not re-leased or auto-granted.
