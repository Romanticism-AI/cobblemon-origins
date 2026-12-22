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
