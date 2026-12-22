# Earned capture-stock barter (OFF)

A future licensed same-realm exchange trades four genuinely earned plain
Red Apricorns for one genuinely earned refined plain Copper Ingot, the
exact complementary recipe bundle. A specialist who has surplus gathering
stock can obtain the other profession's material rather than being forced
to level both gathering and Blacksmith. No price, currency, NPC sale or
cross-realm transfer is invented. Actual shared node contention still
applies; this only permits transfer of already earned stock credits.

Both native inventory snapshots have 41 exact cells; deterministic
stack-first debit/output only in main inventory slots 0..35. Existing
armor/offhand and unrelated custom repair materials stay exact. Physical
stock with no owner credits, full receiver capacity, aliases, old nonce or
foreign realm refuses the whole event. Total pair credit vector is
conserved, never minted. The two participants each have independent owner,
session, operation nonce and revision plus a single immutable barter intent.

The fresh optional CaptureSupplyWithBarter schema stores that exact order
using the shared CAPTURE_BARTER paired owner fence only. Both sides reserve
and START together in the shared coordinator; no incompatible duplicate
owner lock. Existing local legacy capture order preparation refuses while
either paired owner writer is outstanding. Separate native receipts must
authenticate exact world/deployment/session, shared owner-plan hash and
revision, full stock inventory/credits and two distinct native file hashes
on the same bounded saved tick. Partial native readback, stale or lost
freeze, foreign receipt or one-side failure leaves both shared locks
unresolved. Atomic SQLite credit settlement commits both owners together
and stores both canonical signed receipt wires for restart verification.
Only the shared coordinator's separately verified joint settlement may
release both owners. No auto-release on dispatch or fallback credit.

The actual SQLite fixture proves 8 Apricorn credits earned by one owner,
2 copper ingots legitimately earned/refined by another, then exact 4↔1
trade, STARTED restart, invalid/mismatched side and lost freeze refusal,
joint credit commit, crash/reopen before shared release, exact replay,
and independent subsequent assembly of 4 ordinary Poké Balls each.
It uses synthetic native HMAC and file fixtures, not real loaded player
inventory or a native trade host. The old 33-stage journal and receipt
schema remain untouched. No activation, cross-file atomic write, signer
or live authenticated consent is claimed.

## Distinct typed native side marker and durable joint readback
NativeCaptureBarterReceipt defines a separate persistent
origins:final_capture_barter_side_v1 attachment, not a change or migration of
the historical final_capture_stock_v1 marker. Each side's exact credit head
binds owner/world/realm, revision, prior/current nonce, full earned credit
vector and stock unit fingerprints. Native read-only head matching requires
the independent durable lane head, rejects stale historical markers and
same-revision ambiguity, and preserves the actual historical stock marker
in the saved player file. A new future stock writer must explicitly review
and consume this common head; the old stock writer is not silently repinned.

The joint readback candidate requires both distinct exact player files,
full mod registry, actual matching projected 41-slot inventory and separate
side marker, old stock marker preserved, frozen pair before/after both
native filesystem readbacks and fsync, exact same shared trade/intent/tick
and independent before credit-head binding. If only one save is present or
valid there is no JointProof. The private proof object exposes precisely
the two canonical receipt wires; no actual signer, native save writer or
runtime mount exists. Detached native test verified actual typed codec,
historical head/stale rejection and fail-closed missing native registry.
An independent Java→Python fixture verified both canonical wires and
credit-head digests byte-for-byte using real detached vanilla stock
fingerprints and explicitly synthetic mod/native-file evidence.

## Candidate native paired writer
NativeCaptureBarterWriter is a separate closed native source candidate.
It requires actual live two-owner identities in the same native server
world, exact shared CAPTURE_BARTER STARTED pair/intent and independent
session/consent/station/freeze, both prior credit heads and persistent
markers, exact native unit registry and complete 41-slot dual projection.
On the native server thread it changes only exact affected main inventory
slots and writes the two separate side markers, while preserving the old
stock markers. The two actual player-file saves are sequential, not
filesystem-atomic. Any partial/uncertain mutation quarantines both owners;
only the separate joint off-thread readback can create a proof and the
shared fence remains until independent joint durable ledger settlement.
The explicit writer is OFF and refuses activation without a separately
approved exact native runtime. Strict Java21 compile and activation-refusal
test passed; no game boot, actual inventory write, actual save or live
barter claim.
