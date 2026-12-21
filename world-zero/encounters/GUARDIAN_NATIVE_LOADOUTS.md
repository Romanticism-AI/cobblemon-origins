# Native Guardian move envelopes (nine proposals, OFF)

Each of the nine already authored Guardian proposals inherits the
existing character/player gate at levels 3, 6 and 10; the proposed
native Pokémon level is 5, 8 and 10 respectively. These are separate
levels. The table does not grant evolution or capstone approval and
does not modify the authored milestone file.

Move identities, earliest native learn levels, PP, accuracy, power,
format eligibility and target rules are checked directly against the
pinned Cobblemon 1.8.4 native species declarations and its exact
bundled battle metadata. The explicit modest damage envelope is
30–50 base power per attack. Native high base stats will still matter;
no player damage calculation, AI balance, real combat or victory
is inferred here. Fissure, Eruption, Magnitude, sleep spam, evasion
boost and Past-format moves are excluded. Powder Snow is an expressly
limited early Ice encounter spread move only.

| Guardian | Native level | Proposed ordered moves |
| --- | ---: | --- |
| Moraine Intake — Swinub | 5 | Powder Snow, Tackle |
| Iceglass Relay — Snorunt | 8 | Powder Snow, Astonish, Leer |
| Whiteout Roost — Sneasel | 10 | Scratch, Leer |
| Reedglass Sluice — Poliwag | 5 | Water Gun |
| Fulgar Runworks — Magnemite | 8 | Thunder Shock, Tackle |
| Thunderhead Array — Luxray | 10 | Thunder Shock, Tackle, Leer |
| Cinderline Quarry — Numel | 5 | Ember, Tackle, Growl |
| Blackglass Hoist — Rhyhorn | 8 | Smack Down, Tackle, Tail Whip |
| Ashen Crown — Camerupt | 10 | Ember, Tackle, Growl |

A typed read-only pre-battle comparator checks exact species,
standard form, native level, health, ordered slots, move IDs and
full PP. It cannot establish that a native Pokémon is the reserved
Guardian, that an authenticated player contributed, or that a
match deserves rewards; those remain separate host duties. Three
exact Python tests passed; the typed compiler used the independently
rebuilt pinned official/Fabric/Cobblemon ABI and the nine pure
shape/refusal cases passed. No native Pokémon instance was inspected,
assigned moves, spawned or battled. The original nine proposal and
reward-policy states remain unchanged.

    python3 -B world-zero/encounters/guardian_loadouts.py --catalog EXACT_STAGE_II.json --jar EXACT_COBBLEMON.jar --out NEW_PROPOSAL.json
    python3 -B world-zero/encounters/verify_guardian_loadout_abi.py --catalog EXACT_STAGE_II.json --typed-inputs EXACT_COMPILE_DIRECTORY

A proposed baseline observation now also requires exact native maximum
HP at observation time, no persistent status and an empty held-item slot.
A weakened specimen, healed-but-statused specimen or item-bearing specimen
is not comparable to the authored baseline even with the same moves.
This does not enforce fixed IVs, EVs, Nature, Ability, ownership or live
battle outcome. The comparator still provides no readiness authorization.

## Closed native PvW start binding proposal

`GuardianProposalStartGate` connects the typed neutral loadout comparator
to the existing `ReceiptAuthority.ServerView` callback contract. The
reviewed reservation source must identify the proposed dungeon, exact
original native entity, Pokémon object, world and enrolled owners; a
matching species or UUID alone never admits a battle. At the actual
start callback boundary the adapter would verify same native original
entity/world/ownerless uncatchable nonclone, exact ordered neutral move
profile, live dedicated online Overworld and exact original cohort.
Both capstone minimum two and Reedglass canonical solo scope are
preserved. Existing room authority remains required.

The in-memory start fence admits at most one native opponent per run,
prevents concurrent alias reuse, expires with the original binding and
checks exact original object references on terminal reads. Terminal
reads intentionally do not demand full HP or a still-loaded defeated
entity, because fainting may dispose of the entity. The adapter never
registers native events, chooses a boss, spawns one, edits moves or
grants any reward. It is not mounted in Fabric or connected to a live
reservation source.

The existing strict ABI verifier now compiles the typed adapter against
the pinned native stack and runs nine offline candidate shape/start/
terminal binding tests, including foreign entity/world/UUID, wrong
cohort, wrong form, duplicate run, object substitution, and expiry
denials. No native battle or authenticated client was executed.

## Closed executable battle pattern proposal

`GuardianTactics` adds distinct, deterministic encounter rhythm using
only the existing nine native move envelopes (no fabricated attacks):

| Dungeon | Signature / ordinary action | Opening posture |
|---|---|---|
| Moraine | Powder Snow every third turn / Tackle | none |
| Iceglass | Powder Snow every third / Astonish | Leer once on turn 2 |
| Whiteout | Scratch | Leer once on turn 1 |
| Reedglass | Water Gun | none |
| Fulgar | Thunder Shock alternating with Tackle | none |
| Thunderhead | Thunder Shock alternating with Tackle | Leer once on turn 1 |
| Cinderline | Ember alternating with Tackle | Growl once on turn 2 |
| Blackglass | Smack Down alternating with Tackle | Tail Whip once on turn 1 |
| Ashen Crown | Ember alternating with Tackle | Growl once on turn 2 |

At <=35% native HP, a boss alternates the existing signature and basic
move and skips utility (single-move proposals remain single-move).
Targets rotate among currently legal living opposing native targets.
An unavailable/disabled/depleted move is never forced, utility is
not repeatedly used as a fallback, and an unrecognized move or
gimmick receives no proposal. The typed candidate requires the exact
registered PvW battle, original reserved actor/Pokémon and current
start fence. It constructs an ordinary native `MoveActionResponse`
candidate only if the pinned native `isValid` agrees. The cue is
returned beside the proposal, not published or submitted.

The future native battle host still must authorize, schedule and deliver
the telegraph and consume the response exactly once. The current code
does neither; it is not an AI registration, live balance result, or
approval of any of these nine proposed bosses. Strict native ABI
compilation and nine offline pattern/phase/legal fallback tests run in
the existing reference verifier.

### Optional native choice dispatch adapter (no installation)

`GuardianChoiceAI` implements the pinned Cobblemon `BattleAI.choose`
ABI. A future reviewed host may explicitly furnish it at creation of
the **unchanged exact PokemonBattleActor class**, and bind it after the
already verified PvW start. It requires the same current reservation,
native actor, battle, original Pokémon and exact request/moveset for a
single living guardian slot; forced switch, pass expectation, ended
battle, changed request, absent authority or unsupported shape delegates
to the existing stock AI. At most one legal custom selection and one
immediate cue is offered per native turn/request; duplicate/reissued
or reversed turns and retired adapters cannot replay the override.
A refused/re-entrant cue burns the override, not a native dispatch.

The pinned bytecode reveals a subtle off-by-one: the normal
`TurnInstruction → PokemonBattle.turn → BattleActor.turn` calls
`AIBattleActor.onChoiceRequested` before the new battle.turn field is
published. The wrapper verifies those exact ordered call sites
(BCIs 50, 46, 122 and 24 respectively) before deriving the next
logical turn. Every other callback uses stock choice. It does not
change Cobblemon's own `setActionResponses` validator, mustChoose
transition, or `checkForInputDispatch`; it returns the selected
ordinary `MoveActionResponse` through the stock AI callback. It never
calls the native response writer or dispatches a second Showdown
action. The cue is a same-selection advisory, not a tested delayed
reaction window.

The pinned ABI verifier checks exact native call sites and compiles
the wrapper against the generated candidate loadouts; pure fixtures
verify next logical turn/foreign-stack refusal, one-turn request
fence, duplicate/reissue/expiry/retirement and unbound stock fallback.
It also scans candidate bytecode for forbidden direct response
writer/registration calls. No actual guardian AI was installed,
native choice callback invoked in a battle, or boss approved.

## Separate symmetric multi pair proposals (OFF)

Stock Cobblemon 1.8.4 `BattleBuilder.pve` accepts one player and
one wild Pokémon. `GEN_9_MULTI` provides two actors per side, one
active slot per actor. The exact nested Showdown simulator allocates
four player sides for multi and refuses start until all four are
present. Native registry uses alternating sides (p1/p3 on the first
side, p2/p4 on the opposite). The old one-wild Guardian proof
requires exactly one defeated wild actor; it is **not** evidence of
either member's contribution to a symmetric four-actor encounter.

| Canonical pair dungeon | Guardian proposal | Separate supporting specimen proposal |
| --- | --- | --- |
| Moraine Intake | Swinub Lv5 | separate Swinub Lv5, same envelope |
| Iceglass Relay | Snorunt Lv8 | Swinub Lv5, Moraine envelope |
| Fulgar Runworks | Magnemite Lv8 | Poliwag Lv5, Reedglass envelope |
| Cinderline Quarry | Numel Lv5 | separate Numel Lv5, same envelope |
| Blackglass Hoist | Rhyhorn Lv8 | Numel Lv5, Cinderline envelope |
| Whiteout Roost | Sneasel Lv10 | Snorunt Lv8, Iceglass envelope |
| Thunderhead Array | Luxray Lv10 | Magnemite Lv8, Fulgar envelope |
| Ashen Crown | Camerupt Lv10 | Numel Lv5, Cinderline envelope |

Supporting wild actors are new unapproved proposals using existing
realm-specific neutral profiles. No NPC substitutes for either
original human seat. The support has a distinct native entity and
Pokémon UUID; both specimens must independently match the proposed
prebattle profile and both must faint. Both original human players
must each cause strictly positive, directly attributed native damage
to one of the two exact opponents. Facing, being enrolled, self-harm,
residual damage, and the other player's damage alone do not count.
The bounded candidate records one damage instruction identity only
once and requires the exact ordered human sessions to remain current
through matching native End then post-registry-close Victory.

The pinned DamageInstruction first retrieves the most recent native
causing instruction from its InstructionSet; its actual HP write is
deferred through `postActionEffect$lambda$0$1`. A future reviewed
interpreter hook must pair the specific queued closure with its
originating DamageInstruction and call before/after at the actual
HP setter, not at the scheduling method's return. This is a typed
read-only adapter candidate, not that hook; no hook, multi factory,
native access authority, boss approval, progression journal or
reward writer is installed. Direct attack evidence is deliberately
conservative; healer-only contribution awaits a distinct verified
native healing mechanism and play balance. All eight canonical pair dungeons have a distinct two-specimen proposal.
Reedglass remains a solo dungeon: its existing envelope is merely
referenced as a wild support in Fulgar, and its actual solo path is
unchanged. In the two level-3 pair dungeons, a second distinct native
individual of the same species avoids introducing a new unreviewed
loadout or ecology; pair balance remains unmeasured.

Exact nested Showdown and damage ABI are independently pinned by the
existing offline loadout verifier; synthetic identity/HP delta tests
exercise only the pure policy, not actual native battle callbacks.
