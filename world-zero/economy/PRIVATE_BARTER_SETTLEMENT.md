# Two-account Threshold Archive barter: durable draft, OFF

The original historical Articuno↔Moltres quote and optional three-realm
quote remain untouched. This private SQLite layer uses the exact Threshold
Archive dry stands (721042ba…) and the existing pairwise quote unchanged.
Each party offers exactly one genuine Q1 material from their **own** realm:
Frostpine Timber, Stormfern Fiber or Blackglass Copper, in any of the three
cross-realm pairs supported by the quote. The receiver must have an already
empty normal slot. At least two authentic repair ingredients are retained for
Articuno and Zapdos, and three for Moltres; the opposite realm's incoming
stock cannot satisfy that condition. No Gold, price, bonus quantity, signature
item, currency, rank, native item writer or teleport is part of this lane.

A future reviewed host must verify each player's real authenticated account
and independent current login session, issued paid-service/tool profile,
whole current inventory with owner/revision and exact native slot metadata,
one live pair-specific consent per actor and the real world/court/clock.
Consent binds the same session and inventory revision, explicit other owner,
rendezvous and single-use nonce. Both complete snapshots are read twice.
A process-local token is additionally refreshed and consumed on the same
saved-world tick. A recovered JSON plan is not that token.

| Stored phase | What it means and how it may proceed |
|---|---|
| P | Both owners locked in one SQLite transaction. No handoff exists. A later real quote on the saved clock can expire it after the lease; the nonce remains used. |
| H | Exact candidate handoff durably recorded. Only its opaque current-handle token can attempt one dispatch. Not automatically reissued after restart. |
| D | A still-current handoff token was consumed and dispatch was recorded. Missing/partial/ambiguous native evidence retains both locks indefinitely, including across restart. |
| S | One exact jointly committed native save covers both owners and full inventories. Acknowledgement and release of both locks commit atomically; any replay is a no-op. |
| X | Prepared but never handed-off opportunity expired. Both locks released. Never treated as a native transaction. |

One joint receipt must bind both owners' pre/post inventory revisions, all
36 exact before and 36 resulting ordinary slots on each side, and the full
per-unit native metadata fingerprints independent of stack count. A receiver's
fingerprint must be copied from the actual donor's offered unit, including
native data not displayed by the quote. Other slots and whole-prestate
fingerprints are checked. The atomic receipt cannot be a pair of separate
successful player saves, a stack label, client assertion, or a scoreboard.
Wrong or incomplete receipts make neither side paid; no debit or pay
method exists here. A restart can reconcile a D order by observing a genuine
atomic native marker, never by performing the transfer again. This model does
not claim Minecraft supports an atomic pair of independent player files.
A production host would first need a distinct reviewed joint write/log and
fresh ownership/pad/consent/clock verification at the actual write boundary.

Local persistence uses SQLite rollback journal with synchronous EXTRA and
directory sync at explicit initialization. A missing retained file does not
auto-create on reopen; do not rename/rollback the trusted directory. Raw
plans and native IDs are private server data, not a player-facing API. The
blocking synchronous journal and recovery checks are not a native tick hook.
No running server, native inventories, real player, new EULA or default
activation has been used. The public opener always refuses.

```sh
ORIGINS_ARCHIVE_JOB=EXACT_THRESHOLD_ARCHIVE_JOB \
  python3 -B world-zero/economy/test_private_barter_settlement.py -v
ORIGINS_ARCHIVE_JOB=EXACT_THRESHOLD_ARCHIVE_JOB \
  python3 -B world-zero/economy/test_private_barter.py -v
```

Tests cover all three pairs and exact Q1/repair conservation, stale/mismatched
owners and scope, fresh same-tick handoff, final donor metadata, incomplete,
extra and wrong receipts, concurrent shared-account attempts, transaction
rollback, global receipt/nonce replay and abrupt separate-process termination
after persisted dispatch. Those tests use real filesystem SQLite with
synthetic observations. The exact predecessor quote still matches its
original known digest.
