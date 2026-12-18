# Whiteout stock native actor compatibility (OFF, no player)

`whiteout_npc_boundary.py` is a read-only staging check, deliberately with no launch path. It reopens the exact nine-field pristine save and all 18 canonical packs, checks 1,018 signed Crown Perch blocks, verifies the exact archived separately closed Whiteout spawn smoke and NPC queue smoke, and inspects the exact Cobblemon native ABI with the JDK's `javap`.

```sh
python3 -B world-zero/qa/whiteout_npc_boundary.py \
  --stage /absolute/exact-nine-field-stage --cache /absolute/exact-fabric-cache \
  --seat /path/to/exact-Whiteout-Guardian-Seat-OFF-v2.json --javap /path/to/jdk21/bin/javap
```

**Expected decision: `DENIED_NO_PLAYER_NATIVE_WILD_ENTRY`.** The stock specimen on the signed block is a WILD `PokemonBattleActor` formed from its original live `PokemonEntity`. Cobblemon's `forceBattle` still takes a real native server player, calls `PokemonEntity.canBattle(player)` and queries that player's native party; the latter rejects busy/unbattleable/battling/owned/dead specimens or a busy party. The existing stock callback queue validly runs two native `NPCBattleActor` objects and does not enrol a WILD actor. Assigning Sneasel to an NPC party changes ownership and actor type; inserting a mixed fight directly into BattleRegistry would test an operator-created fight, not normal wild admission. Neither work-around is used. We do not claim the native engine cannot run any mixed fixture, only that it would not meet this signed specimen's normal admission boundary.

The usable result is exact physically seated native Sneasel spawn/closure, separate two-NPC native engine/closure, and explicit denial of transferring the latter's proof into Whiteout. In the private NPC harness itself, the terminal receipt now additionally requires both native stock move choices, a real Showdown move/damage/faint/win and finalist HP consistent with a single surviving winner; a terminal callback alone is insufficient. This stronger code was compiled and unit-tested offline, not booted here. Nothing opens an existing gate, produces an item, or proves public Alpha.

Next eligible Whiteout battle test requires authorized current native players with eligible parties, the exact rooted Iceglass prerequisite and ordinary frozen Whiteout roster, signed room controls, and actual native battle result. Egg, rewards, capture and faction credit are separately gated; no player identity can be inferred from an NPC winning a fight.
