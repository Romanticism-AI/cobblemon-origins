# Private durable drop mailbox

The drop delivery coordinator now has a concrete local SQLite sink available for
offline verification. A receipt and all entitled items are committed in one
transaction; two independent writers return the same receipt for an identical
claim. A mismatched recipient, payload or policy is a conflict, not a second
insertion. Lookup checks the underlying item rows before returning a receipt.
The public entry point remains disabled: no file is created by calling it.

Run `python world-zero/wildlife/test_canonical_drop_mailbox.py`. A forced failure
on the second item tests real rollback, while an outbox acknowledgement failure
tests reconciliation across independently opened local databases. These tests
use internal test identifiers, not user accounts, native victories or real
in-game inventory. SQLite durability assumes supported local storage and file
locking; do not place the mailbox database on an unsupported shared filesystem.

Before activation, an authenticated server-side provider must verify a real
eligible defeat, an approved item/rate policy, and routing to the correct
world-specific mailbox. No player can redeem any entitlement through this
module. Moving an item from the mailbox into native inventory is a separate
recoverable commit boundary and remains unimplemented.
