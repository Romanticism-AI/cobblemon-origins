# Capture stock v2 durable continuation (OFF)

Fresh `origins/capture-supply-ledger/5/cb094-v2-head` database only. Historical
stock and barter ledgers are not migrated, aliased, or reinterpreted.

Normal harvest, refined Copper Ingot, Poké Ball assembly and native thrown
stock acknowledgment now have an independently verified CAPTURE_STOCK shared
owner scope and native v2 receipt. Exact prior credit head, canonical full
inventory projection, action/session/tick/selected slot, native file digest
and evidence authentication are mandatory. The local SQLite transaction
commits the owner credits and node/recipe/throw state together with immutable
raw native receipt, tag, independent shared plan and file digest. Shared
release is deliberately separate: the coordinator has to call
`durable_stock_v2(scope)` and verify the exact committed settlement before
authorizing the unfreeze. Restart can reproduce only that exact receipt;
v1 recovery cannot bypass this separate writer.

The real SQLite test rehearses two parties harvesting 8 Apricorn and 2 raw
Copper, refining twice, both consenting to the 4 Apricorn ↔ 1 refined
Copper exchange, assembling four balls per owner, and spending one ball via
the selected stock throw. It includes bad native HMAC, wrong prior head,
lost freeze, refused v1 paths, restart before separate shared settlement,
wrong shared scope and conservation of earned credits. The inventory and
native receipt host are synthetic: no live crop, registered capture handler,
authenticated player, native world/save or installation is claimed.
