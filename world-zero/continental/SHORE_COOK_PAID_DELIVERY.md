# Shore Cook: paid concrete-slot delivery (OFF)

The optional `shore_cook_paid_delivery.py` consumes exactly the V3 scoped Shore Cook package (`a9364af7…`) and the canonical Workshop paid-delivery replacement (`52e5c08c…`). The original builders, historical inputs, and Windfold V3 stock provider are unchanged. The Cook compatibility metadata now binds the new exact Workshop peer. Cook has no duplicate objective writer in the Workshop; the actual shared load/tick tags merge without replacing one another.

The inherited Cook order used to place its Cake first, attempt two real Q1 River Pith, and then try to remove the Cake if that debit was short. The replacement checks for a vacant normal slot, confirms the exact debit, consumes one player-local delivery witness before attempting insertion, and only records existing practice and once-paid profession XP after native placement success. No capacity means no payment. Failed or short payment never places a Cake or earns XP. This conserves outputs, not crash-atomic materials: an interruption after payment or a rare placement failure can still lose ingredients, and the pack does not guess a refund. This candidate does not activate anything, create XP for fishing, or change existing grades, rank, per-player bonuses, or eligibility.

```sh
python3 world-zero/continental/shore_cook_paid_delivery.py \
  --shore /path/to/Shore-Field-Cook-Scoped-XP-OFF.zip \
  --paid-workshop /path/to/ORIGINS-Workshop-Paid-Delivery-OFF.zip \
  --out /path/to/Shore-Field-Cook-Paid-Delivery-OFF.zip
ORIGINS_EXACT_SCOPED_COOK=/path/to/old-cook.zip \
ORIGINS_EXACT_PAID_WORKSHOP=/path/to/paid-workshop.zip \
  python3 -B -m unittest discover -s world-zero/continental -p test_shore_cook_paid_delivery.py -v
```

The regression interpreter models payment and command receipts, not an authenticated native server; its controlled interruption and impossible-short controls do not establish a player-reachable exploit. Parser acceptance should also be checked against the current core plus all 19 addon positions, replacing only Cook and Workshop in V3 (with the standard parser-only Field Signs shim where Cobblemon cannot be loaded).
