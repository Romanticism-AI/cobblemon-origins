# Native NPC-only boundary: unregistered, compile-verified

The pinned official Cobblemon 1.8.4/1.21.1 JAR SHA-256 is `77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978`. Class descriptors and bytecode inspection show:

- `NPCBattleActor(NPCEntity, PartyStore, int)` creates a native NPC AI actor from an actual party. `BattleSide(BattleActor...)` and static `BattleRegistry.startBattle(BattleFormat, BattleSide, BattleSide, boolean)` expose the ordinary engine path. `BattleBuilder` offers player-vs-NPC/player-vs-wild helpers, not an NPC-vs-NPC convenience helper or evidence of a built-in matching GameTest.
- The pinned `PokemonBattle.isPvW()` bytecode starts by finding a side with ActorType.PLAYER and returns false when none exists. Participant class and authenticated admission are additional gate requirements, not something an NPC victory can satisfy.
- `CobblemonEvents.BATTLE_VICTORY` and `BATTLE_ENDED` are native observables. These callbacks alone do not prove an actual Cured Hide drop, a native inventory write or a durable receipt, and should never be manually posted in this test.

The separate, unregistered Java fixture accepts two real disposable NPCs already holding distinct one-member healthy parties. A future pinned harness must confirm exact NPC entity identity in a private throwaway empty instance, create honest legal combatants, tick on the owning thread, and enforce a bounded timeout and clean shutdown. The fixture itself contains no entrypoint, commands, server startup, entity spawn, or synthetic test player. The fixture starts through the general native registry path only; positive observation demands a natural matching victory and end, distinct winning/losing NPC actors, native turns/Showdown messages, zero players, non-PvW status, and zero lookups/observations by the actual pinned WildDropEndObserver. If any part is missing it cannot pass. Close unsubscribes; it never manufactures a battle end or force-publishes an event.

This can eventually provide a negative control **only**. It cannot prove an authenticated host payout, classify an NPC as eligible, register a Cured Hide producer, satisfy a boss/player victory requirement, or justify reward/receipt generation. No canonical Cured Hide payout is enabled by this fixture. The existing `build_private.py` explicitly enumerates other Java sources; this class is not bundled. The separately gated `npc_battle_qa` package owns the disposable
test-only entrypoint. In V1 its server stopped cleanly before registry
start because a fresh NPC did not yet have a party store. V2 attached an
NPC-owned `NPCPartyStore` through the public runtime API and the real
registry emitted STARTED. That process then exited without a native
turn, result, or verified clean-stop marker. V2 is unsuccessful and
cannot attest payout denial. This confirms registry admission on a
zero-player fixture, not a completed native battle.

Private raw log digests: V1
`f59c4a14321b809f2914e3585fe1edf635d0394c1ef704c122116e92b16c30ba`,
V2 `0c89bde86fef0e1f7e5f172fee209ae17a567edda56759d26af3c067d9e0e0a6`.

## V3 diagnosis and opt-in passive transport progress

V3 started the real two-NPC registry battle in a zero-player private
server and shut down cleanly, but its test never received a qualifying
native ending in 1,200 fixture ticks. The original log SHA-256 is
`f1229b2d69f39af880cdc3481a5d92b0601d6fddab2d0a18f1485d4191e7e1aa`.
It shows real Graal Showdown startup and the two fixture start/timeout
markers. The absent console battle chatter does not prove zero native
turns: the native engine retains bridge frames separately and a muted
battle still appends its battle log without echoing to console. V3 did not
inspect either retained stream before disposing the instance.

Offline inspection of the exact Cobblemon 1.8.4+1.21.1 classes:

1. `BattleRegistry.startBattle` puts the battle in its real registry and
   starts Showdown before returning; it is not a win. The ordinary
   `ServerTickHandler` calls `BattleRegistry.tick()` before any
   connected-player loop, so adding a fake player would be incorrect.
2. Graal's `sendFromShowdown` enters `ShowdownInterpreter`, which
   copies incoming messages into that exact `PokemonBattle`; a native
   `RequestInstruction` stores sanitized action requests. Native
   `TurnInstruction` sends its ordinary choice notification; the stock
   NPC is an `AIBattleActor` that responds to it using its real AI.
3. A concrete possible pre-turn stall lives in `InitializeInstruction`:
   it waits for both native send-out counters to clear before setting
   started. `SwitchInstruction` increments a counter and only decrements
   when `sendOutWithAnimation` resolves successfully. The latter wraps
   callbacks into its own future without relaying a null or exceptional
   inner send-out. A failed send-out or no ticking entity can therefore
   hold initialization indefinitely. This is a proven upstream code path,
   not an observed identification of V3's failing branch. The offline
   retained world has a valid bedrock/dirt/grass flat generator despite the
   startup codec warning, so that warning alone is not the cause.

A separately authorized run of the **same private fixture** may use
`--trace-progress` with the normal explicit fixture approval. It emits
read-only snapshots at ticks 20, 40, 80, 140, 240, 600 and 1,200 while the
battle exists. It counts only native incoming start/request/switch/turn/
move/damage/faint/win/error tokens, and records requests, available moves,
response types, actor/entity ticking ages, original/effective owner,
beam stage, HP, send-out counters and dispatcher type/queue. It intentionally
does not call potentially stateful `canProceed()`. Inactive defaults,
1200-tick bound, stock actor choices and the result criteria are unchanged.
Token unit data is parser input only, not a simulated test win or receipt.

Interpret the next trace before changing anything:
* Registered but zero frames: investigate the actual Graal bridge and
  server dispatch; do not inject synthetic Showdown messages.
* Native switch/start frames and a persistent pending send-out: check ages,
  loaded footing, owner and entity/beam witnesses. If the intended release
  room does not tick or the native entity is refused, correct only the
  disposable physical fixture. Never clear the counter or force started.
* Started with legal requests but stalled choices: follow the observed
  request/AI and outgoing response path intact before selecting any
  alternative stock strategy.
* Applied moves/HP but missing callback: distinguish a long live battle
  from event partition/ownership mismatches. Do not count callbacks,
  trust player IDs, or award from guard diagnostics.

## Native V4 trace and opt-in stock choice barrier

The V4 diagnostic really crossed the Graal bridge. Both native stock
specimens entered the world, both had four legal move choices, entity ages
advanced and the send-out counters reached zero. Applied turn became 1.
At fixture tick 1,200 the incoming stream still held exactly seven frames
with two initial error tokens and no move, damage, faint, or victory; both
actor requests were gone, queue empty and HP still 60/41. The captured
fixture stopped normally; this was a failure, not an authenticated fight.
Native log SHA-256
794315146eaeb683a31c439835fd7a528062c1b56680e3eb3eedea539ef5c305.

The pinned turn bytecode sends the choice packet to all actors before
it calls battle.turn(). A stock NPC handles that packet synchronously.
Before the latter call arms the cohort's mustChoose flags, NPC 1 can
supply its choice while NPC 2's flag is still false. The native
checkForInputDispatch() can then write only the nonempty response from
the first actor and clear both requests before NPC 2 receives the
choice notification. An authenticated client normally responds later, so
this is an NPC-vs-NPC ordering defect, not evidence of inability to fight
an authenticated player. The two early error frames are a separate likely
effect of native initial team commands outside the preview phase.

The private --native-choice-barrier experiment records only each real
NPC choice notification for the exact current engine request. On the
main-thread fixture tick it waits for the real engine mustChoose
flags for all actors with actionable requests before delivering their
stock super.onChoiceRequested() calls in the original order. It never
sets a flag, fabricates a move, emits a message into Showdown, ticks the
engine, bypasses login, raises the deadline or couples its diagnostic to
an actual raid. The unchanged default private fixture still uses original
NPC actors without the barrier. The optional trace additionally counts
each side's real outgoing native commands and classifies incoming errors
without retaining arbitrary raw command payloads in the summary.

Native PASS requires the existing actual victory and end callbacks (not
timeout, forfeit, fake or manual event); zero drop observer host lookups or
accepts, zero authenticated actors and no PvW or player eligibility.
No NPC-only success can satisfy a real guardian, loot, Alpha fight or
authenticated player progression test.

The exact V5 stock-choice barrier run passed, with two native choices
delivered at fixture tick 94, both directions accepted, one genuine
move/faint/victory in applied turn 1, and actual Victory + End callbacks
at tick 258. The two startup errors were directly classified as
PREVIEW_NOT_ACTIVE; they were not the reason the stock path stalled.
No players were present, no player-side reward lookup or acceptance
occurred, and all dimensions saved. The local report
npc_battle_qa/Native-Stock-NPC-Negative-25589.json retains the restricted
native evidence and the explicit no-Alpha/no-player boundary.
