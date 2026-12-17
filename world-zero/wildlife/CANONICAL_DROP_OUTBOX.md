# Drop transaction recovery (offline, no activation)

The storage lease retains an exact claim, recipient, policy digest and item plan.
An empty roll is recorded so it cannot become a paid roll on replay. A repeated
claim cannot replace the recipient, approval policy or items. When a worker
crashes, lease recovery returns the original byte-for-byte plan and digest.
Old worker tokens cannot acknowledge a recovered claim.

This is not a Cobblemon event provider or an item giver. The public entry point
rejects use without creating a database. The internal storage types do not
authenticate victory or delivery; tests use synthetic UUIDs and unused fixture
item identifiers. A reviewed production host must implement both boundaries:
server-only native proof and an inventory sink that atomically stores the
claim key alongside item insertion. After a crash between insertion and
acknowledgement, the replacement worker must query the sink for that existing
durable receipt or use the sink's idempotent insert with the same claim.
Checking the outbox alone cannot prevent two inventory insertions. No file
in this module registers a runtime hook or changes an approved drop table.

Run `python world-zero/wildlife/test_canonical_drop_outbox.py`.
