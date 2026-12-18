# Zapdos Field Ledger: a private first-hunt progression

This opt-in field rehearsal turns two existing terrain/proof tracks into
one ordinary progression. It authors no new road, bed, spawn list,
population weight, class experience, drop, resource, aggression or public
dungeon unlock. Existing Leegrass and Rushwater command receipts do not
prove this progression. Rainwake stays late-tier geometry.

| Order | English marker | Player route / undertaking |
| --- | --- | --- |
| 1 | Leegrass Moss Seam | 204 dry geometry edges from Stormlee. Request one uncatchable L2 Pidgey (F004). From the off-road stand, look at that exact native specimen, then record it. |
| 2 | Leegrass Trail Notch | Withdraw by 7 reversible dry steps from the stand to the signed trail. |
| 3 | Rushwater Open Bank | 634 edges from Stormlee. Request one uncatchable L2 Spearow (F059), then use the same observation protocol. |
| 4 | Rushwater Entrance Bank | Withdraw by the signed 49-edge route. The ledger closes; Reedglass Sluice remains separate (2,076 geometry edges from Stormlee). |

Both specimens remain level 2 to avoid an early level spike. One admitted
living Zapdos Adventure player level 1–3 must explicitly opt in, and the
operator arms a fresh disposable instance. Only that issued profile's
exact nonzero canonical ID can continue. A different nearby player,
wrong realm, death, missing eligibility, incorrect look or out-of-order
attempts cannot advance. The actionbar/tellraw signs are scoped to trial
participants; no default signs or terrain edits. Native server-side
PlayerPredicate.looking_at verifies the real eye/raycast and visibility
against the uniquely marked exact type, species, level and uncatchable
status, not a crosshair approximation or a player report. The entity must
also still be at the signed bed; no teleport or NoAI is applied to make
the check pass. The Anvil proof checks dry fixed eye lines (6.004/8.336
blocks), 9 supports, 27 air blocks and reversible withdrawals. Rushwater's
route stays at least 3 blocks off the original Stormfern work faces.

Two globally persistent attempt boundaries cap the entire instance at one
intentional spawn for each habitat (two total); occupied beds cannot
start. An unverified post-spawn check burns the disposable attempt. Reload
disarms without reopening exhausted or in-progress state. Do not combine
with the standalone Leegrass/Rushwater pilots; the ledger refuses either
open pilot gate. No killing, force-loading, sweeping or natural spawn is
part of the ledger. Disarm and discard the isolated save afterward.

Compile against exact ten-field terrain and the pinned catalog:

```sh
TMPDIR="$NAMED_WORKSPACE_TMP" python world-zero/wildlife/zapdos_field_ledger.py \
  --terrain "$TEN_FIELD_TERRAIN" --catalog "$STAGE_II_CATALOG" \
  --out Zapdos-Field-Ledger-OFF.zip --private-proposal-only
```

Optional --parser-fixture Zapdos-Field-Ledger-DO-NOT-INSTALL.zip strips
load/tick tags, keeps both macro bodies inert, and mirrors the two
predicates in parser-only advancement conditions for the official stock
1.21.1 codecs. It is not deployable. Verification here is offline Anvil,
source regression, and command/predicate codec checks. No real player or
game JVM exercised this ledger. A future admitted-player rehearsal
should prove approach, look-away and blocked-line denial, wrong
actor/realm, both withdrawals, durable caps, and steady XP/inventory.
