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
