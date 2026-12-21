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
to one of the two exact opponents or directly heal their wounded ally;
at least one direct attack is still mandatory. Facing, being enrolled, self-harm,
residual damage, and the other player's damage alone do not count.
The bounded candidate records one damage instruction identity only
once and requires the exact ordered human sessions to remain current
through matching native End then post-registry-close Victory.

The pinned DamageInstruction first retrieves the most recent native
causing instruction from its InstructionSet; its actual HP write is
deferred through `postActionEffect$lambda$0$1`. A future reviewed
interpreter hook must pair the specific queued closure with its
originating DamageInstruction and call before/after at the actual
HP setter, not at the scheduling method's return. The typed read-only candidate now has a separate unregistered
Mixin source for the deferred lethal/nonlethal closures and central
HP setter, plus original instruction-set forwarding and heal closure.
A disposable offline transformer verifies the five exact call sites.
No production Mixin configuration, multi factory, native access
authority, boss approval, progression journal or reward writer exists. The distinct ally-heal candidate accepts only directly attributed
Heal Pulse, Floral Healing, or Life Dew (exact native allies target, self-primary, and both original allied active slots in the spread list), exact teammate, same native instruction
set and turn as a genuine positive direct guardian/support wound,
and strictly increased HP without exceeding native max HP. Self-heal,
residual, delayed Wish, overheal-only, substituted instruction, old
wound or already-restored HP do not qualify. Any other native HP
write must invalidate that wound via the future exact interpreter
hook. HealInstruction lacks a stored InstructionSet getter; that hook
must retain its exact original set from dispatch and pair it to
`invoke$lambda$2` at the HP write. Neither hook is installed in a running server; this
is a conservative candidate. A pinned scan of all 90 eligible roots finds only Togepi F029 naturally learns one of these moves by native level 10 (Life Dew, level 8). This is not a claim that any class has an approved MMO skill or that balancing is proven. All eight canonical pair dungeons have a distinct two-specimen proposal.
Reedglass remains a solo dungeon: its existing envelope is merely
referenced as a wild support in Fulgar, and its actual solo path is
unchanged. In the two level-3 pair dungeons, a second distinct native
individual of the same species avoids introducing a new unreviewed
loadout or ecology; pair balance remains unmeasured.

Exact nested Showdown and damage ABI are independently pinned by the
existing offline loadout verifier; synthetic identity/HP delta tests
exercise only the pure policy, not actual native battle callbacks.

The unregistered bridge attaches only to an explicit accepted
candidate object. It preserves native dispatch/dispatchToFront and
the exact Kotlin dispatchWaiting default (1 second), invokes each
stock closure exactly once, and inspects the central HP setter
without cancellation. A foreign setter invalidates an exact wound;
zero or duplicate writes retire the observation. Mixin transforms
and ASM verification touch only byte arrays in a temporary test
configuration; no game class initialization or actual dispatch
execution is claimed.

A separate `GuardianMultiRoster` source candidate constructs typed
native sides but never calls `BattleRegistry.startBattle`. It
rechecks the independently supplied reservation and current original
human sessions; each player's selected linked root must be the
exact native party object, owned by that human, alive, standard form
and not already in combat. Both proposed wild entities must be
distinct, loaded, ownerless, uncatchable, idle and match their exact
loadouts; four Pokémon UUIDs and four physical actor UUIDs must
each be distinct. The assembly uses one bonded lead per original
seat, native playerOwned wrapper (no heal or safe clone), stock
RandomBattleAI and configured native flee distance, matching the
native ordinary PvW envelope. It copies the native multi format;
both original humans stay on one side. No party or live roster was
constructed in the offline test. The user-approved native admission
host and final registry dispatch remain separate blockers.

The post-start observer additionally requires the very same prepared
native format and two BattleSide objects (pinned registry passes
these three exact constructor arguments into PokemonBattle), and
both exact initial linked Pokémon must remain in their original
one-member actor lists through the terminal event. Human UUIDs
must also differ from wild Pokémon UUIDs, because native
PokemonBattleActor uses the latter as its actor UUID, not its
physical entity UUID. A generic four-actor battle cannot be
adopted as a prepared ORIGINS run.

The symmetric result has its own **review-only** HMAC schema
`ORIGINS-GUARDIAN-MULTI-REVIEW-1`: exact run, two ordered human
seats, both native physical and Pokémon UUIDs, both native faint
markers, per-seat verified contribution modes, battle UUID and
observed epoch. The old one-wild schema cannot decode it.
A separate fixture-only SQLite reader checks canonical ordered
pair ticket + strict scheduler stage 3, both currently present,
same world and native Guardian binding, and reserves all four
specimen identities globally across these reviews. Exact repeat
is idempotent after reopen; missing burn, role reversal, partial
presence, old/future receipt, mismatched support or dual-heal
receipt is rejected. There is deliberately no `apply` method:
staging this review does not advance the dungeon, mark a clear,
grant a faction benefit or issue any reward. Production key and
integration remain absent. A cross-language canonical HMAC
vector and scheduler-workflow fixture SQLite tests are automated.

A read-only `GuardianMultiSeatAuthority` candidate now binds the
exact two pre-admitted player/session objects from the canonical
paired controller to a separately supplied signed ticket. It
revalidates the real native connection (online non-local),
world/server thread/game mode/liveness, world clock and nonce
expiry, arm/geometry/room/live scores, 21 frozen and current
score fields per seat, class, death snapshot, and no prior return.
Native `ocs_stage=4` means finished survey controls only; the
durable scheduler's independent stage 3 is the pending Guardian.
Both roles must still match throughout the encounter. The
independent upstream must explicitly validate exact arena
geometry (both specimens and human seats) and linked-root
identity; this class supplies neither nor installs a provider.
No scoreboard writes or native callbacks occurred. The pure
tests negate each expected field independently in both roles
across all eight pair sites (416 cases).

### Existing dry four-seat arena geometry (OFF)

All eight pair dungeons now have precise proposed wild Guardian and
support body envelopes plus two distinct human seats in the **existing**
authored final chamber. No new terrain or voxels were written. Each
wild center reserves a separate 3×3 floor and three-block headroom
envelope; the humans can see both exact wild centers through four
unobstructed static eye rays. Each human has an independent local
ground-level dry retreat to the existing canonical combine stance
with both full wild envelopes excluded, measured as:

| Dungeon | First retreat edges | Second retreat edges |
| --- | ---: | ---: |
| Moraine Intake | 14 | 12 |
| Cinderline Quarry | 6 | 4 |
| Iceglass Relay | 4 | 3 |
| Fulgar Runworks | 8 | 8 |
| Blackglass Hoist | 8 | 5 |
| Whiteout Roost | 4 | 4 |
| Thunderhead Array | 8 | 9 |
| Ashen Crown | 5 | 4 |

The geometry proof reads exact existing region bytes and canonical
placement manifest 8248567b…; output manifest SHA
12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a.
Native read-only checker refuses missing/unloaded or changed dry
witnesses; each initial original player and wild specimen must
occupy the corresponding exact proposed position. During a future
battle it checks the static witness set and a conservative local
human movement rectangle, not continued physical presence of a
fainted opponent. The independently approved host must select the
correct phase and preserve reservation identity; nothing here
spawns, teleports, installs, activates or claims visual/play
approval. This verifies local retreats only, not a new complete
campaign traversal. Exact geometry regeneration, Python contract
and 2,084 synthetic native witness/refusal cases passed.

The closed `GuardianMultiSession` now explicitly joins arena
geometry, native canonical pair score checks, bonded roster assembly,
single same-tick dispatch permission, exact native post-start
observation, deferred HP witness, End then post-registry-close
Victory, and detached terminal review. It rechecks all current
controls and exact initial physical positions before returning
a single dispatch permission for the same prepared object. An
unrelated battle cannot be adopted; a later-tick start refuses,
an early pre-close Victory cannot consume the review, and
repeated terminal callbacks cannot reissue it. Geometry switches
from exact initial pads to the local bounded native witness after
dispatch; terminal cleanup detaches HP observer state. The
independent signed upstream, actual native event registration,
actual battle registry dispatch, private production key, approved
boss/loadouts and live progression remain absent. No fake start or
victory was executed. 23 pure lifecycle checks verify the
one-shot state transitions and wrong identity/tick refusals.

The separate fixture-only signed reservation draft derives from the
actual signed canonical pair admission ticket after exact scheduler
stage 3: original ordered role IDs and levels, unchanged group
revision/digest, two present unqualified seats, same native Guardian
entity, nonce, native world clock and original expiry. It freezes
the two proposed linked root UUIDs and the four wild specimen
identities plus exact arena hash and signed original ticket digest.
Draft payload/MAC and four wild identity burns persist atomically;
same exact retry is idempotent, changed draft or a reused wild UUID
cannot replace it. A different fixture key is mandatory. Shared
faction policy drafts default to refusal; the separate opt-in
fixture path below requires independent original faction authority. Strict typed Java parser validates the
exact HMAC and draft IDs/time/arena; its optional native comparisons
match the same actual reservation and lead objects but it does not
implement an installed upstream or authorize actual bosses.
Actual signed canonical admission fixture -> control proofs ->
native binding -> frozen draft was exercised with no outbox or
stage progression; deterministic Java/Python HMAC vector matches.

The fixture review reader now requires the independently signed
frozen reservation draft and its four identity burns at both
reservation binding and receipt verification, including on repeat.
The exact original canonical ticket digest, ordered levels, arena
hash, wild IDs and independent draft HMAC must match; the review
signing key must differ from the draft issuer key. A lost draft
burn or damaged MAC rejects an otherwise intact review. The
end-to-end fixture exercises actual signed canonical entry,
control proofs, native Guardian binding, signed draft and then
review staging; the durable scheduler still remains at stage 3
with zero reward outbox entries. None of these fixture operations
establishes live authorization.

### Independently reviewed full-map V1 and V3 (separate OFF scopes)

The historical room manifest remains unchanged (12b625dd…).
All eight region archives differ on the preferred assembled full
map; the old native exact checker correctly refuses Cinderline's
three changed support cells. Full V1 archive
860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06
was separately read and regenerated. Its exact arena manifest is
203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003.
The optional V3 archive
f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a
has the same eight arena region bytes but a different complete
archive, and therefore receives its separate arena manifest
e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416.

Both independent native region reads reproduce all 1,038 witness
positions, all four per-site static eye rays, and both local
retreat paths per site exactly. At Cinderline only three supports
changed: (-1694,94,1242), (-1694,94,1243), (-1694,94,1244) from
blackstone to tuff bricks / polished tuff / tuff bricks.
These are still exact solid dry supports; no altered headroom,
ray, retreat, or placement. Every new region hash is pinned
separately from the old room bytes. No terrain edits or visual
approval were performed.

The historical native reader accepts only the old room manifest.
An explicit full-map reader requires the independently selected
V1/V3 enum, matching full source archive bytes, and its matching
manifest; crossed archives/manifests fail even with identical
regional bytes. The session additionally requires independent
installed-world scope from the upstream provider, exactly matching
both map and manifest pin; a missing scope or old room scope
cannot authorize either full map. Old signed reservation drafts
remain room-only and cannot confer full-map authority. No full-map
signed provider or activation is installed. 4,168 exact full-map
witness/refusal cases and six crossed scope refusals are automated,
with real archive verification separately executed offline.

Optional symmetric tactical choices are now a separate closed
adapter. The Guardian retains the existing proposed rotation and
opening/low-HP rules; the support's **custom override** only uses
its existing basic single-target attack and never adds spread,
utility spam or a second low-HP phase. Both choose among exact
original living human actors from the native legal move targets;
their alternating offsets target opposite humans when two remain
eligible. If one human remains, native legal targets determine
the remaining choice. No allied target or friendly-fire spread
override is selected. The exact native ordinary turn callback
stack, one request/turn fence, legal response validation and
immediate cue consent are mandatory. If any check, custom basic,
PP, or cue acceptance is unavailable, the existing stock AI
dispatch remains responsible; stock legal fallback is not
claimed to obey the custom rotation. A future presentation host
may accept ordinary strike cues without broadcasting spam.

The roster/session can opt into these two wrapper instances only
with an explicit reviewed cue sink and then bind each after the
exact prepared native start; default roster remains stock AI.
Cleanup retires both wrappers. No direct native response writes,
published AI registration, live combat, or balancing claim.
318 pure policy cases across eight pair sites cover the support
basic envelope, refusal and opposite target offsets. Full
native typed compile verifies the actual action-selection ABI.

### Explicit full-map signed drafts and durable review separation (fixture only)

V1 and V3 each require a separately selected exact source archive
and corresponding full geometry manifest at both draft issuance
and review construction. The historical room-only draft and
review formats remain distinct unchanged. New forms
`ORIGINS-GUARDIAN-MULTI-FULL-MAP-DRAFT-1` and
`ORIGINS-GUARDIAN-MULTI-FULL-MAP-REVIEW-1` include both full
source map SHA and exact selected arena manifest SHA. Their Java
typed parsers/canonicalizers reject historical/full or V1/V3
substitution even with a recomputed valid HMAC. A native session
freezes the accepted arena scope in its terminal Review; the
writer cannot reinterpret it as another map.

SQLite fixture scope tables require different stable draft/review
keys for each map, and reject keys reused across either another
map or the other role. One run can freeze only one exact draft;
same original run cannot be relabeled into another geometry
scope even if the regional bytes match. Review binding and
ingest validate the exact independent full draft, keys, original
canonical ticket digest, ordered roles, exact specimen and burn
state. Origin scope survives review replay and cannot be adopted
by historical or other full-map readers. The actual V1/V3 source
archives were independently used in two signed canonical entry
fixture flows through control proofs, native entity binding,
separate draft, distinct review, crossed archive/manifest/key/
payload refusals and exact repeat. Neither flow advances
the durable stage or creates an outbox reward. CI tests cross-
language exact vectors and source manifest pins; the archive-
dependent fixture runs when the two explicit source inputs are
provided. No installed native provider, production key, actual
battle start, progression or activation is supplied.

### Separate offline scheduler promotion exercise

Staging any review still leaves stage 3 unchanged. A distinct
`FixturePromotion` bridge is explicitly gated on the same
fixture Scheduler/ReviewInbox database connection. It verifies
the exact stored review HMAC/payload digest, selected map scope,
independent signed frozen draft, both specimen burn ledgers,
original ordered strict present pair and actual scheduler
native binding. It refuses old single-wild inbox rows, unrelated
preexisting scheduler proofs, missing original seats, conflicting
replay, and any unapproved faction/reward policy. Only an explicit fixture
promotion invokes the existing fixture scheduler's Guardian
proof transition. Its atomic marker retains the full review
digest, exact scope, battle/guardian proof digest and run; an
exact repeat after restart requires the same scheduler proof
and victory history and cannot create another clear or reward.

Actual signed canonical fixture sequences were exercised for
historical-room Whiteout, full V1 Moraine and full V3 Whiteout.
Guardian promotion reaches return/egg gate, capstone early
return and single-person egg are refused, both-person synthetic
egg opens return, both independent synthetic returns complete
the fixture milestone, and restart between returns retains the
proof. Repeated promotion produces exactly two original
fixture milestone clears; no policy means zero reward outbox
entries. The existing separate signed faction authority is not
substituted or granted by this bridge. All observations here
are fixture inputs, not native player battle, egg, exit, field
reward or live clear evidence. No production consumer exists.

### Independent shared-faction fixture path

An explicitly supplied existing `SharedRealmAuthority` on the
same fixture scheduler connection can authorize the already
defined shared-faction policy only. Draft issuance checks that
the signed canonical admission really used that policy and has
the same independently signed original faction/realm/deployment/
two original owners; default draft issuer refuses it. Promotion
again checks independent signed original membership at the
receipt epoch and current promotion time. A corrupted original
faction MAC rejects promotion even with a correct symmetric
review. Default promotion refuses shared faction; no arbitrary
other reward policy is accepted.

The actual existing faction authority remains the **only**
explicit fixture reader for the first completed capstone group
entitlement. It is never called automatically by promotion or
returns. Historical and full-map V1 actual canonical fixture
flows exercise original faction-required admission, independently
signed faction binding, controls, native binding, symmetric
draft/review, explicit promotion, both-person synthetic egg and
both returns. Neither promotion nor the final returns create a
faction ownership/boon row. Only the separate explicit faction
review after both returns creates its one symbolic shared
entitlement, with exact original faction and members; restart
and repeat retain just one ownership/boon/achievement and deny
a different faction. No individual item outbox, actual native
player reward, production faction authority or approved effect
mapping is claimed.

### Independently reviewed economy physical V3 scope

The selected full geometry containing the physical Cook Cinder
Nook successor is a **third** full-map scope, V3-PHYSICAL:
source archive
9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b,
exact arena manifest
4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e.
Independent regeneration reads that raw archive, confirms all
eight arena region bytes equal V1/V3, and reproduces all 1,038
witness positions, values, four per-site static rays and both
per-site dry local retreats exactly relative to prior V3. The
same three Cinderline material differences remain explicit
relative to the historical room source. V1, V3, and old room
manifest hashes are unchanged.

The native full reader, session scope gate, signed draft and
durable review/promotion all require this exact third map and
manifest selection; it cannot borrow a V1/V3 scope or key merely
because the relevant regions are equal. The three actual source
archives were independently read and all crossed source/manifest
substitutions refused (6,252 full-map exact witness/refusal
checks, 12 manifest scope substitutions). Distinct physical V3
Java/Python draft and terminal review HMAC vectors were checked.
Separate signed canonical fixtures on this actual raw geometry
exercise strict Ashen Crown pair review→promotion→egg→two
returns→restart, and a separate independently signed Whiteout
faction review fixture (one symbolic shared entitlement only
after the existing explicit authority). All crossed map and key
paths refuse; zero individual reward outbox, no real gameplay/
production provider or native clear is claimed. Economic
resources and profession authority remain independent of this
arena scope review.

### Dormant guarded native registry dispatch and private durable transport

The source now contains an explicit opt-in native bridge, not a
registered Fabric entry point. A future independently reviewed host
must supply the actual world object, exact selected map scope,
approved original prepared native roster and separate scope-pinned
review key/private directory. The bridge pins that world/scope,
requires current server thread and host approval, revalidates
single same-tick session dispatch permission and burns the original
run once in process **and** via a no-clobber durable private
dispatch marker. Original prepared native format and the same two
BattleSide objects are passed to the single guarded
`BattleRegistry.startBattle(..., true)` call, retaining actual
native PRE cancellation. A failed/uncertain attempt remains burned;
no automatic second registry call or forced combat close is
performed, including after process restart.

The unregistered source subscribes only when explicitly opened by
that future host. Its typed POST/END/VICTORY listeners reuse the
existing pinned producer-stack verification; foreign/nested emits,
unrelated battles and wrong object sides cannot be adopted. Only
genuine matching POST attaches the HP observer. END freezes an
exact result; matching post-registry-close Victory within two
seconds consumes it once. Observer cleanup unsubscribes and retires
state without closing gameplay combat. A reported native start
without the matching observer is explicitly HOLD, not a clear.

A private review-only writer emits fixed run-specific 0600
`.dispatch` and `.review` files inside an independently supplied
canonical 0700 directory. It signs map/manifest, original roster,
lead and wild identities, original expiry, actual dispatch epoch
and world tick into the durable dispatch claim before any native
registry call. The review envelope signs the exact terminal
schema; forced temp-file write, no-clobber link, file/parent
identity verification and directory fsync prevent overwrite or
partial publication. Exact review retry is idempotent; dispatch
retry is never permitted. The explicit fixture-only Python reader
checks both private files, no symlinks, exact length/HMAC, matching
run, scope, original draft leads, expiry and dispatch time, then
stages the existing review without advancing the scheduler.
Inert byte transport tests and actual signed admission fixture
spool tests exercise tamper, duplicate, wrong lead/time, insecure
mode and symlink refusals. Bytecode verifies exactly one registry
call and no combat-close, HP or reward writes. This source has
not been registered, opened against a server, supplied with any
production key/approval, or invoked in real native play.

### Exact signed draft to native source join (unregistered)

The closed `GuardianMultiPrivateHost` joins the immutable signed
original draft to the identical native reservation, verified arena
scope, actual native world object, actual two original lead UUIDs
and four reserved specimen identities. Its draft key SHA pin must
match the supplied key and differ from the independently supplied
review key pin; the bridge checks that exact review spool key
pin. The host re-decodes the original immutable signed draft
against current native world tick/epoch and exact map and
reservation before every relevant decision. It implements both
the same canonical seat Upstream and native dispatch Host; it
can issue only one owned session and the native bridge refuses
any unregistered Host/session association.

An independent currently reviewed approval provider must still
authorize deployment/actual installed-world scope, original
native access and the exact proposed boss/support/linked roots,
prepared native dispatch and terminal review. This provider is
intentionally absent; the draft or host class alone cannot confer
approval. The native seat authority separately checks the actual
connected original player channels/scores and the session verifies
the actual arena and native roster. Neither class is registered at
startup, no actual native provider/key/client has been supplied,
and no start has been invoked. Exact independent key-pin refusal
tests and full typed compile verify the source join.

One bridge subscription set is now shared by many separately
reviewed original party runs in the same exact deployment/world/
arena scope and independent provider identity. Each private
signed run host owns its one original session. A bounded
identity-indexed directory distinguishes original run, host and
session; duplicate/mismatched attachment is refused, and a
retired or expired session is removed independently without
touching another group's active battle. Native callback routing
carries the exact original run host alongside its prepared
objects. The deployment's scope remains independently checked
even after the first run expires; each later run still checks
its own draft, approval and original live native seats. The
single process-wide native event subscription does not imply
one group at a time. Durable per-run dispatch markers retain
once-only registry call semantics. Pure tests exercise two
concurrent distinct groups, crossed owner/session/run refusal
and independent cleanup; no actual event subscription or native
battle has been run.

### Explicit independent operator approval verifier (no approvals supplied)

The private native host now requires the exact dormant
`GuardianMultiApprovalProvider`, not an arbitrary permissive
approval interface. This provider accepts separately signed
operator deployment and per-run envelopes, each under a third
independent approval key pin distinct from the draft and review
keys. The operator deployment envelope binds actual world key,
deployment UUID, selected whole-map and arena manifest SHAs,
private-review purpose and expiry. The run envelope explicitly
binds that deployment, exact run and site, both original human
IDs and linked native Pokémon IDs, separate Guardian/support
entity and Pokémon IDs, each full proposed species/level/ordered
move ID and PP envelope, scope and expiry. A different boss,
support, move/PP choice, swapped linked lead, map, duplicate
identity, altered purpose or expired approval is refused. The
provider rechecks exact independently approved run against the
same frozen signed draft and actual reservation on each phase.

The independent `WorldTrust` source must still verify the actual
installed whole map/deployment and actual authenticated original
human channels, not simply matching arena block witnesses.
No such production trust provider or operator approval/key was
generated or installed. Synthetic parser tests verify exact
scope, loadout, draft and lead matching and invalid re-signed
or expired input refusal; they never register a real approval or
start a native server. This source is explicitly not evidence
that any proposed boss or player access is approved.

### Fourth explicitly scoped starter-restored physical geometry

The combined physical V3 map with starter restorations is
V3-PHYSICAL-STARTERS, full source SHA
02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7,
arena manifest SHA
c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be.
Independent raw archive verification regenerated all eight native
arena region hashes, 1,038 witness states/positions and exact
retreat/ray definitions identically to prior physical V3; the
historical three Cinderline support material differences remain
explicit. Old room, V1, V3 and economy physical V3 manifest pins
are unchanged.

This fourth source is not admitted by equality of eight room
regions. It has its distinct source and manifest scope through
native reader, session, independently signed keys/draft/review,
fixture promotion and separately signed operator approval
verifier. The four exact source archives have been independently
read; 8,336 pure full-map witness/refusal cases and 20 manifest
scope substitutions pass. Actual combined starter source signed
fixture draft/review paths exercised both crossed physical/V3
scopes and successful exact native-fixture Thunderhead Guardian,
synthetic egg, both returns and restart, plus an independently
signed Whiteout faction fixture. Only the existing separate
fixture faction review can yield one symbolic entitlement;
no actual boss, native access, production operator approval,
client play, or direct reward is claimed.

### Installed whole-world provenance and authenticated native channel (dormant)

An explicit read-only pre-launch extraction auditor now compares
all **55** actual installed region filenames and raw bytes
against the independently selected whole source archive and arena
manifest. It rejects extra/missing/changed files, symlinks and a
world with a session lock; it records the exact canonical region
inventory digest, canonical root path SHA and device/inode.
The four authorized-for-review source archives were individually
extracted into temporary test directories and checked, then a
deliberately corrupted region was rejected. These are unsigned
offline preflight reports, not evidence of an actual installed
server. The audit doesn't claim level.dat or datapack contents
from a geometry-only archive; those remain separate installation
checks.

The unregistered `GuardianMultiInstalledWorldTrust` accepts
only an independently signed pre-launch installation receipt
under a fourth distinct installation key. It binds the exact
deployment UUID, full map and arena SHA, one of the four exact
complete 55-region inventory digests, actual canonical root path
SHA and device/inode, preflight time, expiry and explicit purpose.
Room-only is rejected as full installed-world provenance. At
runtime it would resolve the actual native server save root
(not a caller-provided look-alike), reverify the immutable
receipt and root identity, and require the exact dedicated
overworld server in actual online-mode, on the server thread,
with no native authentication fallback. The receipt asserts
pre-launch bytes; it does not claim all region container bytes
remain immutable after legitimate server saves. The arena
witness checker still validates current native loaded blocks.

The same trust provider would verify each actual native player
and current registered network listener/connection by object
identity: real current player manager entry, matching native
GameProfile UUID and nonblank name, open **non-local** channel,
actual overworld and online dedicated server. Pinned bytecode
shows the dedicated server reads its online-mode property, the
ordinary non-local online login branch invokes the real native
Mojang session service, and username/auth-server failure only
allows vanilla fallback when method_3724 is true; the trust
candidate explicitly refuses that fallback. This is source
verification, not a login service invocation or client auth
claim. Operator approvals require this exact trust provider and
distinct installation/draft/review/operator key pins. No actual
signed installation receipt, production keys, actual native
client, server process, login, or activation has been produced.

### Deterministic dormant native review library

The pinned offline verifier can now package the native symmetric
source after all typed/fixture checks succeed, using
`--candidate-jar-out` and optional `--candidate-proof-out`.
This is a separate **review library**, not a registered Fabric
mod, and leaves the existing legacy private Guardian JAR untouched.
A strict production class allowlist includes exact generated
loadout, native scheduler/arena/approval/dispatch/transport code
and its required internal classes. All internal symbolic class
references are checked; Java 21 class version is mandatory.
The library includes the immutable historical room manifest plus
the four exact full-map scopes independently. It does not include
Fabric metadata, entrypoint, Mixin config registration, test
classes, offline transform harness, approval/key material or
runtime discovery. Existing Mixin source classes remain dormant.

The embedded exact build proof records relative source paths and
SHA-256s, generated native loadout table and canonical catalog
pin, Mojang/Cobblemon/loader/intermediary/nested Kotlin input
pins, Java compiler and options, every production class hash and
five geometry file hashes; a separate receipt records archive
hash and embedded proof hash. Fixed ZIP entry ordering,
metadata, timestamps and compression make the archive
deterministic under the same toolchain. Two independent full
compiles with actual four-map fixture inputs, javac 21.0.13.1,
different remapped-reference container hashes and the same
pinned source produced byte-identical library and outer proof.
Observed library SHA
294e170305e3f0a7601dddfdd853e79c0467da9f537cb15a1147eca73ff837f1
(212,835 bytes; 96 production class files, five geometry
manifests, 103 total archive members). Embedded proof SHA
ee2412a83ccf5f5e91dbe72d75aa95f8f39ebf339ab6d4a496280d17657f0d36;
outer proof SHA
87a6a43c49b45d9801aa6e57c554deae56215a1d480f4f3ff81a587b732cfd.
CI publishes the dormant library and build receipt alongside
existing offline compile evidence. Actual native start,
registration, operator approvals, client authentication and
production activation remain unexecuted.


### Actual bundled Showdown simulation, not a native player clear

The exact bundled `showdown.zip` (19fd277e...) executes the pinned
Cobblemon multi format offline. Each four-slot battle refuses to start
until the fourth slot is populated. The terminal protocol identifies
both winning actor UUIDs, not just the engine's first winner name.
Sixteen deterministic seeds for each of two legal same-realm root pairs
per dungeon use neutral IV15/EV0, natural level-up moves, and a simple
type/power player policy. Results (wins/16, median turns):

| Site | Baseline | Alternative |
|---|---:|---:|
| Moraine | 16, 4 | 16, 3 |
| Iceglass | 16, 4 | 16, 3 |
| Whiteout | 16, 5 | 16, 4 |
| Fulgar | 16, 5 | 16, 3 |
| Thunderhead | 7, 7 | 16, 4 |
| Cinderline | 16, 7 | 16, 2 |
| Blackglass | 1, 6 | 16, 1 |
| Ashen Crown | 11, 8 | 16, 2 |

The extreme Fire-to-Water matchup is an actionable draft balance gap:
Psyduck/Gible trivializes Blackglass whereas Charmander/Numel often
loses; a blanket nerf would worsen it. This small synthetic experiment
does not determine a population win rate, optimal build, or approved
final boss stats. Togepi's actual native-level-8 Life Dew protocol is
self-primary p3b with spread p1a,p3b after an actual opponent wound;
teammate HP changes 22 to 27/27. The self heal is explicitly not
contribution. Same-turn actual HP receipts remain mandatory; no source
hook is registered or exercised in Minecraft.

### Separate paired draft balance screening (OFF)

An optional CI workflow dispatch now runs `study_guardian_multi_balance.py`
with 32 deterministic seeds per pair, four same-realm linked-root pairs
per dungeon, and the separately named A/B/C/D alternatives. The original
Guardian/support roster and actual signed map, admission and progression
sources are unchanged. Each sampled Pokémon is native level 5, 8 or 10
per admission tier; moves are checked from the pinned native natural
level-up table, ability from the native available abilities and stats
are ordinary legal IV/EV distributions (no custom HP writer).
Root roles in individual output are read from the exact canonical
90-root Stage II registry. The four pairs (in order below) are:

- Articuno: Piplup/Swinub, Psyduck/Oshawott, Sneasel/Snorunt, Togepi/Piplup.
- Zapdos: Shinx/Bulbasaur, Machop/Bulbasaur, Rowlet/Riolu, Oddish/Magnemite.
- Moltres: Charmander/Numel, Psyduck/Gible, Larvitar/Petilil, Axew/Growlithe.

The screening comprises 4,352 actual bundled Showdown turns-to-terminal
battle experiments (34 site-variant records × 4 pairs × 32 seeds).
Candidates A/B/C/D explore normal stat envelopes, legal support
species/levels and native move cadence. For one branch the automatic
default command initially failed to commit choices; fixed by calling
actual Battle.choose with "default", not direct side.autoChoose. No
unresolved outcomes remain in the corrected screening. One Petilil
Cinderline draft nevertheless takes median 27 turns for the slowest
pair and is rejected. No native game service runs.

The diagnostic selection uses exact rational arithmetic: target
observed 72% wins, penalty 4× for shortfall below 25%, 2× for wins
above 95%, absolute distance from 72%, 0.25 per median turn below 3,
0.15 per median turn above 10, 2× censored rate. Lower score is better;
it is a declared heuristic, not an optimal-build claim. Selected
variants are then compared against unchanged baseline on seeds 33–64,
not retuned from the holdout.

| Dungeon | Selected in screening | Unchanged holdout wins/32 | Selected holdout wins/32 | Selected median turns | Decision |
|---|---|---|---|---|---|
| Moraine | B | 32/32/32/32 | 26/32/32/18 | 6/3/4/7 | Shortlist |
| Iceglass | A | 32/32/32/31 | 21/30/32/27 | 6/5/5/6 | Shortlist |
| Whiteout | B | 31/32/32/22 | 29/32/32/12 | 6/4/4/5 | Reject; worsens weakest pair |
| Fulgar | Unchanged | 32/32/31/32 | 32/32/31/32 | 5/3/7/5 | No satisfactory variant |
| Thunderhead | Unchanged | 16/32/26/11 | 16/32/26/11 | 7/4/7/7 | No satisfactory variant |
| Cinderline | D | 31/32/32/32 | 31/32/32/32 | 7/2/4/4 | No material gain; reject |
| Blackglass | B | 2/32/32/31 | 16/32/30/32 | 6/5/4/4 | Shortlist |
| Ashen Crown | B | 26/32/32/32 | 28/32/30/32 | 7/4/8/4 | Shortlist |

The best actionable draft is Blackglass: a lower signature cadence
plus Petilil rather than another Water-weak support, with ordinary
defensive stats, makes the Fire pair more viable without another
one-turn Water clear. The Petilil support is a same-realm linked root
candidate, not an established boss or ecology spawn. No actual
Guardian/support replacement is approved. Ashen's draft similarly uses
Petilil and the native Solid Rock ability. The plausible early
Articuno changes should never be generalized to all levels.

The four roots/type pairings, neutral player IV15/EV0 and simplistic
damage policy omit healing decisions (Life Dew only separately verified),
class skills, equipment, MMO coordination and capture mechanics.
Seed sequences are deterministic, not a randomly sampled player
population; even 32/32 cannot prove guaranteed success. As a rough
interval example *if* 32 trials had been iid Bernoulli random draws,
the Wilson 95% lower bound at 32 wins is about 89%; this is not a valid
population confidence claim for these fixed synthetic seeds. The
shortlist is for further design/real-client review, not activation.

Local execution used Node v24.24.0; the workflow uses the same runtime
major and exact bundled engine SHA. No Minecraft/Fabric server,
authenticated client, approved reward, signed deployment, or player
progression is implied by these reports.
