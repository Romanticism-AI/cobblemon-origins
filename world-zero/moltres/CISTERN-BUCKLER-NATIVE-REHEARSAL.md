# Private Cistern Buckler: native Vanilla proof

Both runs used the exact consolidated archive `d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296` and exact OFF Buckler runtime `001b7e2ebf9e96935fed8e8d86e29d9e606c391a8d68e0f64540dd948ca3d9b5`. Both saved and stopped cleanly; zero unexpected packet reads (one allowlisted recipe-book decode exclusion each). Loopback Adventure QA, not a Microsoft-authenticated player or Cobblemon runtime.

- Initial offhand receipt `b4368b075ab8b72021b551e54b982758bbef4d26343cbb03ec96aeabf8b94194`: real paid first service and Copper mined, three-Copper reserve refusal, one shield at four Copper, one Copper consumed, three preserved, replay refusal, authentic shield model 423279 in native offhand slot 45.
- Capacity follow-up receipt `74a71ecf7e73629bce6e814ee271cb2c18458370edc9fef605fb7c11b7c8fbf8`: repeated those checks. Inert plain cobblestone filled only empty normal inventory slots. At four authentic Copper, a full inventory refused the order without changing Copper, wear, gear, practice, rank or class progression. Opening one designated filler slot did not replay the order. An explicit retry delivered the single shield to that slot; filler removal preserved the genuine shield and repair reserve.

The follow-up proves **pre-debit capacity refusal**, not post-debit rollback. The capacity run does not test projectile blocking. Neither run tests graphical client rendering, the ten-slot equipment ledger, or live/public deployment. The candidate remains off unless explicitly armed in the exact private fixture. Fixture operators positioned the actor at reviewed waypoints and used inert filler only; no Copper or progression was granted.

## Disposable Vanilla blocking comparison

- V1 failed result `a5d574b6ca4e362aebacda7e300aaff452ad7546569e7afd248b8b076e9bdccc` is retained. Vanilla recorded a blocked statistic, but a composite health/identity assertion failed. V1 is not passing evidence.
- V2 passed result `5e81bdbdba1f58f65a613658dfc3a1afeadd51f927eecfc95d984d56288166a4`. Two identical unowned Vanilla arrows struck from the same clear forward direction, with the same earned Buckler equipped throughout. Not raised: native health **20 → 16**, block statistic **0 → 0**. Actively raised: native health **16 → 16**, block statistic **0 → 40** (4 damage in tenths), shield damage **0 → 5**. Vanilla confirmed the exact offhand shield ID, CMD 423279 and identity data before and after; client identity and all capacity/repair-reserve/replay checks passed.
- Opt-in `ORIGINS_BUCKLER_PROJECTILE_PROOF=1` only within the exact private scope. Both trials disabled natural regeneration in the disposable fixture and restored the previous value; no health edits, PvP, Copper or ORIGINS progression grants. Two-arrow fixture verified a Vanilla block, not graphical rendering, Cobblemon combat, post-debit rollback or live deployment.

## Optional Emberwell order preview

The historical output and reserve rule are unchanged by default. The separate
`--player-offer` variant starts OFF, requires the approved court and a
grounded, living, full eligible Moltres profile, and provides a one-time
`[View Cistern Buckler]` prompt. An ordinary player can revisit it with
`/trigger owcb_order set 2`. The menu shows `[Forge]` only with the issued
pick in hand, four genuine Copper and room for the shield in a normal slot.
The order button rechecks all of those before placing the shield and debiting
one Copper. Three Copper remain for pick repair. No materials move when
viewing the offer, and declining cannot reissue a shield.

On archived 865e (disposable loopback Vanilla Java 1.21.1), a non-operator
with a deliberately staged paid profile and fixture-supplied tool/Copper
received the in-court prompt. Wrong-model, reserve shortage and full inventory
denied the relevant preview/order and kept inventory. After opening one slot,
the preview authorized nothing by itself; swapping to the wrong same-base
tool before taking the offered command still denied it. The valid action
issued one shield, retained three of the four Copper and the existing
pick wear/mastery, and replay issued nothing. The gate returned OFF and all
dimensions saved. The known recipe-book packet exclusion is not an equipment
failure, nor was recipe-book presentation tested. This is neither earned
progression, rendered UI, authenticated Cobblemon, loadout nor deployment proof.

Reproduce against the same pinned archive and official Mojang 1.21.1 server
JAR, with the gameplay bot's pinned `npm ci` dependencies installed:

    python world-zero/qa/gameplay/build_buckler_offer_fixture.py EXACT_ARCHIVE.zip NEW_OFFER.zip
    node world-zero/qa/gameplay/buckler_offer_native.cjs EXACT_ARCHIVE.zip SERVER.jar NEW_OFFER.zip --accept-eula-for-this-fixture

The [clean same-save restart proof](../qa/evidence/Emberwell-Buckler-Offer-Clean-Restart-Vanilla.json)
replayed the complete private offer under staged profile/inputs, then used
the normal client action to equip the purchased shield in the offhand.
The server independently reported the exact offhand identity before closing.
The stopped primary player file contained that shield and the issue tag.
After a new native server process opened the same save, the ordinary client
and native console both observed the offhand item; three reserve Copper,
realm and wear/mastery stayed intact. Repeating the real forge trigger
explicitly refused reissue. No scoreboard, inventory or player-file edits
were made between runs. Both processes saved all three dimensions; the
stock recipe-book decoder gap remained excluded.

Use the existing exact runner with the extra
`--verify-restart NEW_RECEIPT.json` argument to exercise this path. It does
not establish crash-time reward atomicity, authenticated play, signature
loadouts or the complete economy.
