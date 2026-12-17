# Private drop delivery coordinator

The staged outbox and future inventory sink live at different commit boundaries.
The coordinator inspects an exact claim receipt before attempting insertion.
It acknowledges only the sink's durable receipt matching the original payload
and recipient. An unknown lookup error is not an absent receipt. A lost response
or failed outbox acknowledgement does not clear the claim: once its lease
expires, the next worker checks the sink and can reconcile the existing commit.

A native sink must make items and their claim receipt one recoverable transaction.
Plain `/give`, adding items and saving an external SQLite receipt afterward, or
remembering it in a process cache are not sufficient. Prefer a native-owned
transactional mailbox where entitlements and receipts share the same SQLite
commit. Materializing mailbox items into player inventory is a **separate**
boundary: require a server-thread, serialized, recoverable player-save record
that carries the inventory and claim marker together. Do not assume autosave or
a successful inventory API call guarantees disk persistence or an atomic commit.
Inventory-full or unavailable players must defer without a partial result.
If the pinned Fabric API cannot prove these guarantees, keep delivery disabled.

The coordinator has no activated factory and does not produce or verify native
battle evidence. No gameplay, mod registration or inventory write occurred.
The tests model crash/retry behaviors with a synthetic sink; they are not
native inventory or battle proof.

Run `python world-zero/wildlife/test_canonical_drop_delivery.py`.
