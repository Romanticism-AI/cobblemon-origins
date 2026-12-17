# Whiteout Crosswind · local paired survey

This isolated, default-OFF layer uses the canonical Whiteout Gate arrival hall,
not the old dungeon Lab and not the rest of Whiteout Roost. The existing
SQLite DuoEnrollment is a fixture-only reference for the three old level-3
rooms. No native party issuer exists for this hall. This layer explicitly does
**not** write, accept or synthesize its party credentials. Its temporary lease
is valid solely for two volunteers in this one room.

1. Each volunteer must be a living, grounded, Adventure-mode Articuno player
   with a canonically bound home/class and level 10. Stand on two different
   reader shelves. Face the actual inlay and select **Observe and volunteer**
   (/trigger owfw_in set 1). The server casts from the current player's eyes
   in the player's facing direction. It accepts only the first sampled non-air
   block at the exact original copper or packed-ice coordinate. It stops on
   other materials and at a bounded distance, and rechecks support/headroom.
2. Two observations must remain valid from two distinct players on their own
   shelves for the pairing tick (within eight seconds). Exactly one valid
   volunteer per shelf is required. The server issues a fresh local serial to
   the matched two readers, not an operator ticket. A missing or ambiguous
   reader is not replaced from a different lease.
3. Both players move to distinct compare pads, Wall Reader north and Vault
   Reader south. Each must choose **Copper Wall / Ice Vault** from their own pad
   within five seconds of the other. One yes is not enough. Wrong choice clears
   both confirmations; both can retry. Completion is acknowledgment only.
   Replay during the same lease does not complete again. Walking out, death,
   disconnect, cancellation, expiry (~80 seconds) or disabling authority
   invalidates the local lease; no banked observation continues after rejoin.
   No gate, inventory, experience, world blocks, guardian or payout changes.

Compared with the dormant survey, this layer uses no display/hitbox actor:
clickable English directions do not obscure either view; authorization is
from current inputs, actual footing and live geometry. Existing layout and
both dry paths remain unchanged. Seat/target coordinates and four
round-trip distances are in the exact-source build receipt, not player copy.

Build with the reviewed Whiteout Gate **Disjoint** Sparse Job and Proof:

```sh
python -B world-zero/continental/whiteout_pair.py JOB.json PROOF.json Whiteout-Paired-Crosswind-OFF.zip
python -B world-zero/continental/test_whiteout_pair.py JOB.json PROOF.json
```

Offline tests cover the two positive ray samples and look-away misses, exact
dry feet/rear access, deterministic ZIP, signed-by-hash source guard and an
independent adversarial local-election model (not Minecraft runtime).
The canonical arrival and alpha class gates must both be armed before the
private operator arm function can succeed. No other pack is replaced, and
this pack is not included in any shipping or rehearsal build.

Pending acceptance: actual Minecraft 1.21.1 parser/function result propagation,
two independently progressed Articuno level-10 clients, a look-away and
blocked/incorrect ray rejection, positive shared comparison, wrong answer
retry, expiry/disconnect with no cross-pair acceptance, and no native state
changes outside this survey. Do not report the offline test as live play.

### Native acceptance boundary

On the exact five-role rehearsal and separate reviewed Whiteout ZIP, the
1.21.1 server parsed the overlay, and two ordinary loopback clients earned
level 10 (45 XP) before the survey. The test refused level 1, wrong-realm,
wrong-facing, solo and expired attempts, required both players on their
own compare pads, cleared an incorrect answer and recorded one matching
comparison. It confirmed unchanged XP, inventory and room authority, then
walked the local rear route without a correction. Checkpoint placement to
reach test subjects was declared; this is not a walk from the sanctuary.
No graphical view, hatching, battle or general-purpose party authority
was verified. The exact-fixture cooperative GitHub job can rerun the
test without a player account; changed archives are reported as untested.
