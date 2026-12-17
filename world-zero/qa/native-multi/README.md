# Native party topology preflight (Minecraft 1.21.1 / pinned Cobblemon 1.8.4)

**No battle was launched.** This is a compile-only layout and a read-only
audit of the exact server JAR and the Showdown simulator inside that JAR.
Neither file is loaded by an ORIGINS mod, CI server, or gameplay pack. The
existing private solo clear remains unchanged.

## What the native code can describe

* The pinned `BattleBuilder.pve` overload family takes one
  `ServerPlayerEntity` and one `PokemonEntity`. Changing its format does not
  turn it into a two-player helper.
* The lower-level public `BattleRegistry.startBattle` takes two
  `BattleSide` arrays. The pinned `startShowdown` orders the first side into
  slots p1/p3 and the second into p2/p4 and serializes the one
  `BattleFormat` type name. The bundled Showdown `Format` constructor makes
  four seats for multi/free-for-all and two otherwise. Its start requires
  every seat, and multi assigns p1+p3 and p2+p4 as allies. A genuine two-
  player **vs one** actor route has no supported three-seat format.
* Two authenticated players' real party Pokémon **vs two real distinct wild
  opponents** is representable with `GEN_9_MULTI` and the public actor and
  side constructors. `NativeMultiTopology.java` compiles this shape with
  distinct player/creature/entity IDs, actual party ownership, and real
  uncatchable no-clone guardian/escort objects. It takes approved identities
  from its hypothetical caller; it authors or spawns nothing. The existing
  `isPvW()` type checks allow all-PLAYER against all-WILD; current
  `GuardianEvidence` nevertheless refuses a second wild actor and requires
  exactly one loser. The current receipt format must not be relaxed.

## Why a combined earned clear is still blocked

The pinned `PokemonBattle.turn(int)` appends all living opposite active
BattlePokémon via `getFacedOpponents().addAll(...)`. This establishes that a
Pokémon faced an opponent on the battlefield, **not** that it targeted,
damaged or otherwise materially affected that specific opponent. In
particular, damaging only the escort can still make a player's roster entry
list the guardian. A party victory event records winners/losers, and one
`BattleFaintedEvent` can identify its killed Pokémon and cause context; those
do not prove two different owners hit the guardian before it fainted.

There is no public battle-damage callback in the exact event registry.
Internally, `DamageInstruction` correlates causer instructions and later
commits damage through its dispatched `postActionEffect` health write.
`MoveInstruction.getUserPokemon` and `getTargetPokemon` are actionable
candidate identities, not an end-of-battle direct-damage ledger. A future
exact-version, independently reviewed native observer would have to join a
real `MoveInstruction`, its exact associated damage effect and verified
health decrease for that target, record distinct authenticated owner/Pokémon
UUIDs with the exact guardian UUID, and reject misses, residual, self/recoil,
escort damage and ambiguous effects. It would then join two owner witnesses
against the same native battle's victory, exact fainted guardian and exact
fainted escort. No observer or payout is implemented here.

Until that test passes and a specific guardian+escort pair is approved, keep
combined party clear/rewards disallowed. If the desired play is cooperative
preparation instead, two-player physically witnessed complementary controls
can remain a separately labeled team survey; any independent authentic solo
guardian proofs stay individual, with no inferred shared 2v1 victory.

## Reproduce without opening a Minecraft client/server

```sh
python world-zero/qa/native-multi/audit_topology.py \
  --cobblemon "$PINNED_COBBLEMON_JAR" --javap "$JAVA21/bin/javap"
python -m unittest discover -s world-zero/qa/native-multi -v
"$JAVA21/bin/javac" -proc:none --release 21 \
  -cp "$INTERMEDIARY_MC_JAR:$PINNED_COBBLEMON_JAR:$KOTLIN_STDLIB:$SERVER_LIBS" \
  -d "$NEW_SCRATCH_CLASSES" world-zero/qa/native-multi/NativeMultiTopology.java
```

The typed source uses 1.21.1 intermediary symbols, so give it the exact
Fabric-remapped server JAR plus its existing server dependencies. Do not
package output classes into an installed mod. No test fixture substitutes a
real player, sentinel, damage event, or win.

### Damage attribution: no runtime observer

`postActionEffect(battle)` resolves target/cause and **queues** work; its return
does not mean HP was applied. The private queued handler then schedules another
callback: nonlethal uses `dispatchToFront` and private
`postActionEffect$lambda$0$1(target, newHealth, ...)`; faint uses a separate
`dispatch` and private `postActionEffect$lambda$0$0(target)`. Each calls
`Pokemon.setCurrentHealth`. The pinned static audit checks that separation.
The native instruction and public victory/faint events do not expose a committed
pre-hit HP value. Neither postActionEffect entry/exit nor a later polling tick
can isolate a setter from adjacent instructions.

`PostActionDamageCandidate` is an unregistered, read-only ABI contract, not a
runtime API. Its caller would need a version-pinned, synchronous before/after
observer at the exact **nonlethal** setter invocation, mapped to the original
`DamageInstruction` by trusted provenance not currently exposed by that
setter's parameters. The contract checks exact live battle object, target
receiver, both native target projections, original guardian identities and
ownership, adventurer/owned party slot, native causer and one unmodified
single-target simple move with exactly one damage instruction from that move.
Any optional damage metadata, spread, residual or alternate provenance,
redirection, nonpositive loss, lethal path, and stale/duplicate sequence are
excluded. A narrow false negative remains unknown, never negative gameplay
progress. Thread-local sequence checks are for the same server observation
thread only, not proof of authentication, source provenance, or transport.
The code cannot authenticate a future caller or infer that its two calls
really bracket one setter. No trusted adapter or watcher is provided; no raw
Showdown stream is intercepted. Keep all party rewards disabled.

The static audit and typed compilation do not establish attribution against
real clients. `DamageSequenceTest` runs pure synthetic history/HP regression
without even putting Cobblemon on the execution classpath.

### Draft Whiteout complementary-role composition (not a reward route)

Physical contributions are deliberately not based on HP attacks. A healer can
be the Wall Reader; each seat independently rays its real inlay from its
assigned authored footing and confirms its own pad in a fresh two-person
comparison. A future eligible battle would require those same two real
sessions, both their bound Pokémon, and distinct exact guardian and escort
entities/Pokémon on the opposing alliance. Survey comparison, co-presence,
`getFacedOpponents`, faint events, two unrelated solos and simulated fixtures
are not that battle.

`party_composition.py` models a narrow offline format for this concept, and
only for Articuno Whiteout Roost in one pinned overworld instance. Two
canonical role receipts from the physical observer and one separately
HMAC-authenticated four-slot native receipt must match the exact same
trusted attempt, realm, world-instance ID, connection epochs, role map,
reviewed room proof and proposed wild roster proof. It validates source
separation, ordering of both role statements before battle start, same
short comparison window, ordered native alliances, distinct exact IDs,
expiry and claimed replay keys. The returned object has only evidence
fingerprints and replay claims. It is explicitly **not a durable
acceptance**, registration, clear flag, XP, guardian/hatch/faction or prize
authorization.

The current repository does not implement these trusted producers:

* The Whiteout pair overlay yields a transient voluntary survey serial and
  acknowledgment, not a closed authenticated attempt publishing separate
  role observations. A real server-side physical producer must observe
  each successful authored ray and correct grounded pad confirmation while
  both exact sessions are active, preserve their pairing/window, and bind
  to a current no-rejoin authenticated attempt before issuing its two
  observations. Scoreboard polling/log text alone cannot mint these receipts.
* The native four-actor shape is compile/static evidence only. Whiteout has
  no approved spawned guardian+escort association for this contract. The
  future native producer must verify the exact generated 2v2 registration
  before the event, then validate the actual Cobblemon victory callback with
  both correct winning seats and losing guardian/escort, without participant
  disconnect/replacement or mismatched wildlife. No public solo proof (the
  actual Reedglass handoff is solo-only) is substitutable. The same
  authenticated connection epochs must still be live in the callback.
* The trusted registration/binding service, per-installation independent
  keys and replay sink are not supplied. Durable consumption would need
  one atomic transaction across all replay claims and current expiry,
  with typed namespaces, persistence after restart, and explicit
  operator/release approval. No new ledger or integration was added to
  `guardian_inbox.py`, `verify_reedglass_receipt.py` or
  `faction_milestone.mjs`. HMAC authenticates a producer, not underlying
  facts when producer code is absent, compromised, or synthetic.

`python -B -m unittest -v test_party_composition.py test_topology_contract.py`
tests synthetic witnesses only: same-run positive composition, cross-realm or
cross-instance inputs, wrong roles/slots/session/roster/issuer, stale,
missing, double and conflicting evidence. It cannot certify a native fight,
real players, or any form of damage or reward.
