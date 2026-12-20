# Paid Blacksmith XP at the supervised Hangingwater forge (OFF)

The Articuno supervised smelt previously turned two owner-stamped
training ore into one training ingot without contributing to global
Blacksmith progression. The current Workshop's Blacksmith award was
only for a paid Blackglass Rivet in Moltres. This optional successor
keeps the authored Articuno site, issued training pick, original level-6
route, foreign-realm exclusion and one-time recovery intact. It neither
sets local Mastery nor opens a recipe, profession tier, realm rank,
commercial tools, native signature gear or Gold.

The exact paid order first checks two owned Q1 training ore and one empty
concrete main-inventory slot. It debits exactly two, then places one
same-owner ingot in that reserved slot, then consumes the receipt before
awarding through the existing global Blacksmith action. Full bag or
partial debit cannot place an ingot or award XP; a lost placement after
payment cannot reissue, refund, or award. This is synchronous order
conservation, not durable crash-atomic payout.

A paid smelt gives 6 XP (+6 once). The existing 0 / 16 / 40 / 80 / 132 /
196 / 272 / 360 / 460 / 576 thresholds are unchanged. Two valid orders
reach level 2; 95 reach level 10 from zero through this source alone.
Three authored 800-tick renewable workfaces model 4.5 ore/minute at
saturated steady-state, or at most ~13.5 XP/minute before interruption,
travel and workshop costs. It is slower than a dedicated crafting route,
not a measured player time. Repair never awards XP.

Exact replay and tests:

```sh
export PYTHONPATH=world-zero:world-zero/continental
python3 -B world-zero/continental/frostiron_training.py FIELDS NEW_TRAINING_ZIP
python3 -B world-zero/continental/frostiron_recovery_order.py NEW_TRAINING_ZIP NEW_RECOVERY_ZIP
python3 -B world-zero/continental/frostiron_paid_blacksmith_xp.py \
  --recovery NEW_RECOVERY_ZIP --workshop EXACT_V5_WORKSHOP_ZIP --out NEW_OFF_ZIP
ORIGINS_FROSTIRON_RECOVERY=NEW_RECOVERY_ZIP ORIGINS_FROSTIRON_WORKSHOP=EXACT_V5_WORKSHOP_ZIP \
  python3 -B world-zero/continental/test_frostiron_paid_blacksmith_xp.py
```

The historical training/recovery SHA-256s replayed exactly at
`bba08d0b…98cfc4` and `ea7d4a59…6cbeb4`. The unmounted replacement is
`2bfebba1f0c7c4bc6a45f33d795862168e054fa0cb743158e31f656b4fb19312`;
never install both training namespaces simultaneously. Four command
harness tests passed. The official 1.21.1 parser accepted the current
V5 pack set, the exact Forge Shelf, Training Pick and this replacement:
5,249 functions / 311,770 lines / 23,882 references, zero rejected.
Only the existing Field Signs parser shim stood in for the Cobblemon-only
typed pack, not the economy or Frostiron functions. No server launch,
native player, paid inventory, or in-game balance was verified.
