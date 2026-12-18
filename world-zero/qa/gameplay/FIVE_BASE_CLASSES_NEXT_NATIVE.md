# Five base classes: next native acceptance evidence

Audit baseline: `c60a30a`, private Java 1.21.1. This matrix is evidence and
proposed checks, not activation or game balance. Guardian test receipts
are intentionally outside these five requested base classes.

| Base class | Strongest relevant evidence inspected | Next missing native proof, not another run of the prior claim |
|---|---|---|
| Warrior | [Triad V2](../../combat/PRIVATE_TALENT_TRIAD.md): native Resistance 40 ticks OFF, 60 with A; clean role isolation. The [individual runner](front_guard_talents.mjs) asserts both branches and includes the simultaneous recast distinction; runner alone is not a receipt. | At matched natural incoming damage, establish that actual HP loss is reduced while protection is active and returns to baseline after expiry. Compare otherwise identical in-scope own-HP trials. First audit a legal common damage source and avoid operator damage/status commands; no foe/realm certification from a fall. |
| Hunter | [Triad V2](../../combat/PRIVATE_TALENT_TRIAD.md): scoped A dealt 4.92 and cross-stance Mage collision dealt zero. [Individual runner](hunter_aim_talents.mjs) already specifies B hit/miss-dependent recovery; don't claim that as new. | Demonstrate independent same-session Hunter contention: two legitimately branched Hunters can approach one occupied legal firing solution without a cast lowering the *other* Hunter's cooldown or damaging a player/unauthorized target. First audit two admitted grounded stances; do not assume the existing one-person pad supports this. |
| Mage | [Individual exact receipt and result](../../combat/MAGE_FOCUS_TALENT_TRIAL.md): Long Focus and Condensed Pulse damage at measured stances, with base, range, early-fire, occlusion, wrong-class and ordinary target negatives; choices and positive cooldown persisted across reconnect. Triad V2 overlaps B HP and cross-role risk only. | The next meaningful proof is properly entitled Mage spell input against an actual approved native encounter actor, with unapproved/foreign target denial, not another static husk test. Existing OFF caster supports only scoped practice; do not widen it to a real entity or equate this to Bond. |
| Rogue | [Sidestep V3 citation](evidence/Rogue-L4-Sidestep-V3-Public.json): two distinct paid/survey-earned Lv4 choices, actual 0.625/1-block endpoints, wall sweep A pass/B refusal, no blocked-cast cooldown, scratch cleanup. | Same-profile reconnect during real remaining cooldown, then deny recast without any displacement and observe one legal post-expiry sidestep without branch reset or new point. Don't count another wall test or successful endpoint as persistence. |
| Priest | [L4 Aid V2](PRIEST-L4-AID-NATIVE.md): genuine paid/survey Lv4 A/B heals, scoped unique consent, ambiguity, observer withdrawal, temporary Resistance, shortened B recovery, early refusal. It disconnects the *caster*, not the volunteer. | Prove a wounded recipient's unexpired consent cannot be reused after an ordinary same-profile reconnect; establish immediate rejection with zero debit, followed by fresh voluntary consent and real heal. See narrow plan below. |

A Hunter Lv10 branch save/replay/rejoin test checks talent bookkeeping
([runner](level_ten_talent.mjs), explicitly no effect claim). It cannot stand
in for level 7/10 role effects. Existing packages do not establish 5
abilities per class, cross-realm balance, authentic Microsoft/Cobblemon
players, or Alpha battle. These remain separate acceptance gates.

## Staged dry plan: Priest Lv4 recipient reconnect

Use only exact rehearsal `865e134a…` and exact Priest L4 OFF replacement
`4f04c283…`; retain the [existing three-player cap and pack preflight](PRIEST-L4-AID-NATIVE.md).
Never replace the V2 receipt or change the default runner. A later focused
runner needs its own append-only receipt and explicit disposable authorization.

1. Reuse V2's native onboarding/payment and first Moraine survey for one
   ordinary Priest; select Shelter Aftercare (A) once. The same two ordinary
   non-Priests are the recipient and observer. Remove no existing fixture
   inventory. Use V2's ordinary controlled fall to wound both 20→16 and ensure
   entry immunity and Resistance are gone. The observer never volunteers.
2. Move the recipient to the original LEFT court stance and volunteer via
   native trigger. Read positive `owpy_consent`, `owpy_optleft` and
   `owpy_leave` equality from the real player. Disconnect **that** client
   normally while at that stance; native roster must show only the other two.
   Reconnect the same ordinary profile (matching previously observed vanilla
   UUID), verify roster and coordinates without moving out of scope. Require
   positive remaining consent and `owpy_leave` increased by exactly one
   while `owpy_optleft` remains its previous value. If consent cleared,
   expired or the player moved, this specific test is inconclusive, not PASS.
3. With the parent aid and tier 4 gates deliberately armed, cast once. Require
   semantic “No wounded volunteer is eligible nearby”, both HP at 16, no
   Resistance, zero caster cooldown, zero private branch scratch, no progress
   or item/authority changes. An unexpired timer matters: otherwise denial
   could be attributed to expiration rather than session invalidation.
4. Have the recipient explicitly re-volunteer; require snapshot now equals
   the updated leave counter. Same caster, same stance: require native 16→20,
   real temporary Resistance and normal A cooldown, observer still 16 and
   unaffected. Disarm the gates, require clean stop/all dimensions, no
   unexpected packet reads. Keep old/new leave counters, booleans and
   aggregates in publication, not UUIDs, player names or positions.

Static feasibility checked in the exact OFF ZIP: its vanilla `leave_game`
objective is initialized on load, volunteer snapshots `owpy_leave` into
`owpy_optleft`, and the recipient function requires both positive consent and
equality. This checks a genuine runtime unknown: whether ordinary logout
updates the vanilla criterion while leaving this pinned court's consent timer
positive after reconnect. No score, health, damage, effect or session edits
are allowed; no dummy/spawn, extra client, loaned permission or new loot.
