# Private mailbox redemption intent and reconciliation

The existing outbox and mailbox already handle durable delivery **into a
mailbox**. A successful mailbox receipt does not prove an item reached a
player inventory. This private SQLite boundary stores one immutable redemption
intent for that existing exact receipt. It binds the claim, verified recipient
UUID, mailbox receipt digest and one explicitly provisioned world UUID to
the same stable key. Reopening or repeated requests cannot allocate a second
intent. No lease expiration, cancellation, capacity reply, timeout or negative
lookup replaces that key or marks the entitlement redeemed.

A future trusted native witness may report only the read-back marker of a
successful **atomic player-save commit** carrying inventory and the exact
intent together. The marker must identify the committed generation, not the
current inventory after later normal play. On acknowledgement failure, the
pending intent remains and a verified marker can be reconciled after restart.
A bare success signal, mismatched owner/world/claim/digest, or malformed
marker is not evidence. If independent in-flight reads of the same pending
intent return contradictory durable commit digests, the database preserves
the original record but quarantines the claim. There is no automatic
unfreeze, reissue or item materialization.

No native witness or activation path is installed. The public factory
refuses before touching the file. A future host must authenticate the
recipient, provision the authoritative mailbox for its world before use,
and guarantee serialized, idempotent atomic player-save commits. The private
SQLite world binding prevents accidental reuse of the **same initialized
mailbox** under a different world. It does not infer the historical routing
of a copied mailbox or detect independently cloned, pre-binding databases;
production must not permit either as a second authority. SQLite is local-only
and assumes its normal file-locking guarantees.

Run `python world-zero/wildlife/test_canonical_drop_redemption.py`. It uses
test-only receipt UUIDs and fabricated read-back responses. Separate operating
system processes exercise SQLite concurrency; a SQLite trigger forces local
acknowledgement failure. There is no real inventory write, battle, reward
schedule, item rate, account authentication or Minecraft server launch.

The private read-only pending view takes an already authenticated recipient
from its future caller. It exposes exact saved items (ordered by claim with
bounded pagination), differentiating available, confirmation pending and
quarantined entitlements; confirmed paid claims no longer appear. Reading
does not initiate redemption, query the native provider, apply items, or
mark anything delivered. The view itself is not registered as a UI or command.

The private `prepare(claim, owner)` method creates or recovers the stable
pending intent and returns the exact canonical item rows in the same write
transaction. The UI listing is not substituted for this snapshot. A wrong
owner, inconsistent entitlement or quarantined claim fails closed, and a
confirmed claim returns no new delivery. Repeated preparation while pending
is deliberately identical, not a new grant; the eventual native host must
serialize by intent and verify its atomic inventory/marker commit before
reconciliation. No player-facing entry point is enabled.

## Exact stock 1.21.1 save boundary

The [read-only vanilla bytecode audit](../qa/evidence/Vanilla-Player-Save-Boundary-Offline.json)
uses the pinned official server and identifies the classes with the official
Mojang server mappings. Stock PlayerDataStorage.save writes the compressed
payload to a temporary file using a synchronous open option. Replacement is
a sequence of file operations with backup/restore; its public void wrapper
discards the Boolean result and the caller logs exceptions. The move uses an
empty Java copy-option array, not an explicit ATOMIC_MOVE option. Stock loading
can fall back to the previous .dat_old file.

These findings do not prove filesystem-level power-loss failure, and a
readable .dat alone is not a commit for one exact inventory grant.
In particular neither a normal method return, a successfully closed
temporary file, nor a logged save counts as native award evidence. A live
host must establish exact world/actor authority and serialized write plus
read-back of the committed inventory and marker generation from the same
authoritative primary save; absence or mismatched fallback may not regrant
or complete the intent. This audit neither opens player data nor installs
a witness.

    python world-zero/qa/audit_vanilla_player_save_boundary.py OFFICIAL_1_21_1_SERVER.jar

## Owner-bound drop vault (OFF)

The supply audit found that the variety of drops, not just the quantity,
could exceed physical inventory space in all three campaigns (especially
Zapdos). The storage candidate therefore reuses existing **unredeemed
mailbox entitlements**, without inventing a physical inventory deposit,
reroll, currency or new item grant. From an authenticated future host,
an explicit selection of 1–50 exact mailbox claims can be moved in one
SQLite transaction to the owner's same-world vault. Stored claims are
excluded from the ordinary pending list, and ordinary prepare/begin/
reconcile refuse them. Repeating a stored deposit is a no-op; foreign,
already prepared, paid or inconsistent claims reject the entire batch.
A database trigger also rejects stale ordinary direct insert attempts
against a stored vault claim.

The page view returns exact item-ID counts for available, pending and
quarantined groups, preserves distinct tiers and signatures, and can
filter by one exact item ID. It lists complete claims, including the
other item when two independent rolls succeeded. A cursor and 1–50
claim bound keep the read finite; counts are for that page, not global
balance or grant authority. No item is merged by display text.

A withdrawal prepares one complete exact claim using the **same existing
redemption intent key**, changing its vault hold and creating that
intent atomically. There is no alternate payout key or partial
withdrawal of a two-item claim. Its PreparedDrop can be supplied to the
existing closed native inventory capacity reader by a separately
authenticated host; no native provider is activated here. Capacity
failure or absence of a valid committed native save leaves the same
intent and both items pending, even after restart. Lost acknowledgements
reconcile the same stored proof. Conflicting independently obtained
native marks quarantine that single intent and neither route can
regrant it. Completed history remains durable.

The public vault factory refuses without creating a file. Only drops
still in the authoritative mailbox can be stored: direct deposits from
player inventory need a separate atomic native removal+save proof and
are **not** implemented or promised. No active bank UI, storage NPC,
native withdrawal, physical inventory mutation or actual game receipt
observed. Tests use scratch SQLite transactions, exact item identities
and synthetic save-witness responses; independent OS processes test
deposit replay, deposit-vs-ordinary claim race and conflicting native
mark quarantine.

```sh
python3 -B world-zero/wildlife/test_canonical_drop_vault.py
```
