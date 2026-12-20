# First service contracts on the continent

An optional first service circuit uses the actual court, road and safe hunt-margin geography: Stillwing Sanctuary → Frostpine Hollow; Stormlee Sanctuary → Rushwater Flats; Emberwell Sanctuary → Ashford Ember Scrape. The terrain compiler checks the original reservation mask, canonical court receipts, pinned hunt jobs and installer archives, ownership of each stop's floor, no overlap among source terrain cells, and a connected dry round trip. Off by default, including on reload. Not the earlier Lab work-order compiler.

At the correct court, `/trigger owxw_contract` opens the menu. Accept, observe the mapped approach and hunt margin in order, and return. No mob is spawned, fought or marked defeated. The service is one irreversible completion per account and realm. It needs the existing issued starter tool in the main hand, enough wear, and one approved part offhand: basic Stillwing Repair Kit (+9 uses), Stormfern Wrap Q1/Q2/Q3 (+8/+10/+12), or Cistern Fitting Q1/Q2/Q3 (+10/+12/+12). It decrements exactly the selected offhand stack before updating the player's existing tool-wear state. If there is insufficient wear for the chosen grade’s full value, it consumes nothing; it does not downgrade or waste a premium part. Failed checks and cancellation spend nothing. With the onboarding adapter disabled, no new goods, XP, currency or production are granted. Reconnect preserves state; alternate realm, spectator, stale input, geographic mismatch, or a completed state cannot spend anything.

Compile inert with `python3 world-zero/canonical_starter_contracts.py inert.zip`; add `--evidence-root <approved build root>` to bind its `continent`, `macro`, `landmarks`, `neutral` and `hunts` evidence. A later operator would need the canonical arrival authority armed, explicitly enable the appropriate realm contract gate, and separately integrate the genuine local retooling/crafting/harvest and issuing producers. This does not assert those producers are already live in the canonical save. Native parser verification does not exercise clients or crash atomicity between debit and wear update; no live installation or EULA.

### Private onboarding progression, levels 1–3

This optional adapter uses the first three existing canonical XP thresholds:
XP 0 = level 1, XP 1–2 = level 2, XP 3 = level 3. An operator must separately
arm the canonical arrival gate, the class gate, the realm’s service gate,
and then call `function origins_canonical_contract:operator/arm_onboarding`
on the private trial. The onboarding gate resets off on reload; player
receipts do not. It grants no XP for accepting, cancelling, idling, clicking
a trigger, or manually holding gear.

On a newly bound Adventure character, walking onto the verified approach
earns XP 1, walking onto the surveyed margin earns XP 2, and successfully
paying for and receiving the first service earns XP 3. Each transition checks
the active bound realm/class, current route state and loaded physical footing.
Credit is strictly ordered: a skip, alternate realm, repeat, death/arrival
protection, stale or inconsistent progression, or unpaid service cannot
advance the ledger. While onboarding is armed, an unavailable milestone leaves
the route at its current step, and an unavailable final milestone does not
consume a part or restore wear. Fix the missing checkpoint or profile state
and retry. Rewalking a previously earned unpaid checkpoint after cancelling
can restore route position, but cannot grant the same XP a second time.
Begin the circuit with onboarding armed; independent completed service with
onboarding off does not retroactively earn XP.
Cancelling a circuit does not reset XP or permit a paid milestone to be
claimed again. One talent point is granted at each level-up, preserving spent
points. XP 3 stops the adapter: earned level 3 can unlock the first level-gated
dungeon, but level 4–10, actual Cobblemon victory settlement and rewards remain
separate blockers. Legacy `owzc_xp` or vanilla experience are never credited.
