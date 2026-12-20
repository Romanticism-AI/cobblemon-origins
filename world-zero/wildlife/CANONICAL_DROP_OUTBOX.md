# Drop transaction recovery (offline, no activation)

The storage lease retains an exact claim, recipient, policy digest and item plan.
An empty roll is recorded so it cannot become a paid roll on replay. A repeated
claim cannot replace the recipient, approval policy or items. When a worker
crashes, lease recovery returns the original byte-for-byte plan and digest.
Old worker tokens cannot acknowledge a recovered claim.

A leased claim moves to the end of the durable dispatch order in the same
transaction that records its token. If one recipient's claim defers and the
worker polls only after each lease expires, it no longer prevents other
recipients from receiving staged loot. Later arrivals queue behind an attempted
claim, so retries do not wait indefinitely behind new victories either. An
unexpired lease is still ineligible; rotation never changes or reissues evidence
or payload. Legacy databases initialize pending dispatch positions in their
original order, preserving old leases, exact receipts and empty outcomes. Stop
older workers before the schema upgrade; mixed-version writers are unsupported.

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

Run `python -m unittest discover -s world-zero/wildlife -p 'test_canonical_drop_*.py'`.
The fairness regression drives the managed drop pipeline and concrete SQLite mailbox
with two synthetic encounters and a simulated temporary sink deferral; it is not a
claim of authenticated play or of native inventory readiness.
