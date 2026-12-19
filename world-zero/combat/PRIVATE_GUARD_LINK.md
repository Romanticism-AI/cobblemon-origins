# Stillwing Guard Link: private, default OFF, offline only

One nearby qualified volunteer receives Resistance I for two seconds. This is a
proactive cover drill, unlike Warrior Front Guard (self protection) or Priest aid
(healing) / Cleanse (debuff removal). It changes no damage targets, health directly,
combat ownership, creature data, equipment, Bond, XP, or talents. The same exact
reviewed Stillwing sanctuary court proof used for Priest is required; no Priest
overlay is needed. Guard Link is not a released/approved Guardian kit.

The caster must be a legitimately existing Legacy Guardian (canonical ID 6),
eligible for the canonical starter slot, at least L2, and accepted by the canonical
talent ledger (valid XP/level and point accounting). The caster must already have
spent the earned L2 point on A, be crouching and carry a shield in the actual
offhand. Caster and recipient must be standing on the ground in the same certified
court, in range (3 blocks), ordinary Articuno adventure profiles without entry
grace. A non-Guardian must use `/trigger owgl_use set 1` to volunteer for at most
30 seconds, or `set 2` to withdraw; the trained Guardian uses `set 3` to cast.
A departure or death invalidates consent. Existing Resistance of **any** grade
or duration is left untouched. Multiple eligible volunteers or a failed native
effect application consume neither consent nor cooldown. Successful application
uses only that volunteer's opt-in, gives the Guardian a 12-second cooldown, and
does not give self protection. Effect application is court-limited; an already
received two-second effect expires normally rather than clearing unrelated effects.

## Current consent arbitration

Withdrawal and opt-in requests are processed before the cast phase for
everyone in the court. Thus an ally who has already requested withdrawal
in the same tick cannot receive the effect, regardless of which player
the server iterates first. A new timely opt-in is visible at cast time; if
that makes two volunteers, neither receives anything and the Guardian's
cooldown is not charged. Recipient validation also refuses a pending
withdrawal independently of tick order. No change to range, effect,
cooldown, legitimate class/talent prerequisites, or default OFF.

The authored compiler emits this ordering by default. Pass
`--historical-replay` only when reproducing the previously pinned
`4fc2280d…` test ZIP for evidence. Historical play does not certify
the new simultaneous-request case; the current proof is offline
policy, generated commands and native parser syntax only.

## Future native rehearsal contract (not launched)

1. Use a fresh exact private Vanilla fixture with canonical arrival/class,
   Starter Service onboarding XP and talent gates; install only the optional new pack. Keep the
   pack OFF on load; authorized operator arms it for the exact certified floor.
2. Require two actual distinct qualified profiles. The caster must legitimately
   already have the L2 A profile, or earn L2 through published native progression
   receipts: accept `owxw_contract`, walk the surveyed approach for XP 1 / L2
   (hunt margin yields XP 2; the paid repair is not needed for L2), then use
   `/trigger owtal_tree set 21` to spend the actual L2 point on A. Stop at
   preflight if a legitimate Legacy Guardian does not exist. Do not grant class,
   XP/level/talent scores, shield state or consent for a positive claim.
3. Record native player effect NBT on both profiles, private cooldown and current
   ledger before and after. Try wrong role/stance/branch, absent consent, an
   already-Resistant volunteer (separate controlled test), two valid volunteers,
   disconnect (or leave court long enough for the scope tick), an in-range valid
   volunteer then immediate recast, and cooldown expiry plus fresh opt-in; keep
   every refused path mutation-free except voluntary input acknowledgement.
   On success expect target-only Resistance I with <=40 ticks, consent consumed,
   unrestricted progression unchanged, caster cooldown <=240 ticks, no self effect.
4. When practical compare controlled Vanilla native damage on a neutral target
   before vs during the effect in the private rehearsal; effect read-backs alone
   are not Cobblemon combat evidence. Do not count native parser acceptance as a playtest.

Current canonical class picker reserves ID 6: it preserves an existing profile
but rejects new selection. It is therefore impossible to create a qualifying
Guardian from a fresh ordinary canonical profile with this pack alone. An
independently reviewed exact private class variant would need to expose ID6
through the normal sanctuary selection transaction (same fresh-profile guards,
normal L1 and no new XP authority), retain the other five class paths, and leave
production class selection byte-identical. That changes irreversible class choice
authority for the private candidate, so this patch does **not** make that change.

Offline evidence: three unit cases (sampled negative branches and a recast model),
deterministic candidate built from the approved court proof, official Mojang
1.21.1 parser accepted 2,326 combined functions / 145,875 lines with zero
rejects. Static predicate shape was checked; the custom predicate and effect were
not exercised in a game server. No native live cast has been proven.
