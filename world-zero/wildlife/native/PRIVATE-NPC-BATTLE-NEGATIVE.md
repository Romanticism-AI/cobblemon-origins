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
