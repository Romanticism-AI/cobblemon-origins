# Synthetic native NBT delivery persistence rehearsal — OFF

The exact dry entitlement, canonical registry and in-memory capacity plan
can be exercised on a deliberately synthetic Player.dat-shaped binary NBT
fixture. The API creates and owns a temporary directory itself; it never
accepts an actual save/playerdata path or emits an authenticated NativeCommit.
Every old unrelated field and untouched slot is conserved in raw NBT; the
only allowed changes are exact main-slot merge/empty-slot insert and a
synthetic commit marker tied to owner/world/intent/input generation.
Atomic replacement and file/directory fsync are exercised with actual
filesystem tests (pre-rename failure, post-fsync lost ack, concurrent
same-token replay, stale slot, wrong owner, wrong scope, torn input).
No scheme can recover a native online Inventory authority from this fixture.

The exact stock 1.21.1 NbtIo and ItemStack codecs decoded the synthetic
before/after generations including 36 earlier occupied entries (main,
armor and offhand), the 63→64 merge and one new main slot. All unaffected
profile fields and inventory slots stayed exact. This test, like the
capacity probe for all 136 canonical drops, does not authenticate a player,
issue a reward, or permit partial settlement. Live server save/ownership
validation and safe native callback integration remain release blockers.

```sh
python3 -B world-zero/qa/verify_synthetic_drop_persistence.py --catalog EXACT_STAGE_II \
 --runtime EXACT_STANDARD_RUNTIME --server-jar EXACT_MOJANG_1_21_1_JAR
```
